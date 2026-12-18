"""Local integration test for the PyCharm-bundled debugger. No match data."""
from pathlib import Path
import socket
import sys
import subprocess
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import time


def debug(ide):
    helper = ide/"plugins/python-ce/helpers/pydev/pydevd.py"
    target = Path("faultline.py").resolve()
    line = next(i for i,s in enumerate(target.read_text().splitlines(),1) if s.strip()=="if d < 0:")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1",0))
        listener.listen(1)
        listener.settimeout(12)
        proc = subprocess.Popen([sys.executable,str(helper),"--client","127.0.0.1",
                                 "--port",str(listener.getsockname()[1]),"--file",str(Path(__file__).resolve()),"case"])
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
                send(111,3,1,"python-line",target,line,"classify","d == -20","","","False","ALL")
                send(101,5,"run")
                thread = wait(105).find("thread")
                frame = thread.find("frame")
                print(time.strftime("%Y-%m-%d %H:%M:%S"), "SUSPEND",thread.get('stop_reason'),
                      frame.get('name'),frame.get("line"),flush=True)
                assert frame.get("line")==str(line) and thread.get("stop_reason")=="111"
                send(114,7,thread.get("id"),frame.get("id"),"FRAME",0)
                values = {v.get('name'):unquote(v.get('value','')) for v in wait(114).iter("var")}
                print("Frame:",{k:values.get(k) for k in ("m","ref","d")},flush=True)
                assert "-20" in values["d"] and "-80" in values["m"]
                send(106,9,thread.get("id"))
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
    else:
        debug(Path(sys.argv[1]))
