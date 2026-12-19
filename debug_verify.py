"""Local integration test for the PyCharm-bundled debugger. No match data."""
from pathlib import Path
import socket
import sys
import subprocess
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import time


def debug(ide, stress=False):
    helper = ide/"plugins/python-ce/helpers/pydev/pydevd.py"
    target = Path("constraints.py" if stress else "faultline.py").resolve()
    marker = 'return result' if stress else "if d < 0:"
    line = next(i for i,s in enumerate(target.read_text(encoding="utf8").splitlines(),1)
                if s.strip().startswith(marker))
    with socket.socket() as listener:
        listener.bind(("127.0.0.1",0))
        listener.listen(1)
        listener.settimeout(12)
        proc = subprocess.Popen([sys.executable,str(helper),"--client","127.0.0.1",
                                 "--port",str(listener.getsockname()[1]),"--file",str(Path(__file__).resolve()),
                                 "stress" if stress else "case"])
        try:
            conn,_ = listener.accept()
            with conn, conn.makefile('rb') as stream:
                conn.settimeout(10)
                def send(*tokens):
                    conn.sendall(("\t".join(map(str,tokens))+"\n").encode())
                def wait(cmd):
                    while True:
                        packet = stream.readline().decode()
                        if not packet:
                            raise RuntimeError("Debugger closed")
                        k,_,data = packet.rstrip("\n").split("\t",2)
                        if int(k)==cmd:
                            return ET.fromstring(unquote(data))
                send(501,1,"1.0","WINDOWS","ID")
                func,condition = ("verdict","recovery == 301") if stress else ("classify","d == -20")
                send(111,3,1,"python-line",target,line,func,condition,"","","False","ALL")
                send(101,5,"run")
                thread = wait(105).find("thread")
                frame = thread.find("frame")
                print(time.strftime("%Y-%m-%d %H:%M:%S"), "SUSPEND",thread.get('stop_reason'),
                      frame.get('name'),frame.get("line"),flush=True)
                assert frame.get("line")==str(line) and thread.get("stop_reason")=="111"
                send(114,7,thread.get("id"),frame.get("id"),"FRAME",0)
                values = {v.get('name'):unquote(v.get('value','')) for v in wait(114).iter("var")}
                keys = ("policy","delta","recovery") if stress else ("m","ref","d")
                print("Frame:",{k:values.get(k) for k in keys},flush=True)
                if stress:
                    assert "301" in values["recovery"] and "min_shift" in values["policy"]
                else:
                    assert "-20" in values["d"] and "-80" in values["m"]
                send(112,9,"python-line",target,1)
                send(106,11,thread.get("id"))
                if proc.wait(timeout=12):
                    raise RuntimeError("Test process failed")
        finally:
            if proc.poll() is None:
                proc.terminate()


if __name__ == "__main__":
    if sys.argv[1]=="case":
        import unittest
        from faultline import classify
        print(sys.version,flush=True)
        result=classify(-20,(-80,0,10))
        print("RESUMED:",result,flush=True)
        assert result=="reversed"
        suite = unittest.defaultTestLoader.loadTestsFromName("test_regressions.Regressions.test_no_kill")
        assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
    elif sys.argv[1]=="stress":
        import unittest
        suite = unittest.defaultTestLoader.loadTestsFromName("test_phase2.Network2.test_minimum")
        if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
            raise SystemExit(1)
    else:
        debug(Path(sys.argv[1]),"--stress" in sys.argv)
