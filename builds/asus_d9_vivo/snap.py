import sys,threading,http.server,functools,subprocess
d=sys.argv[1];mode=sys.argv[2]
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=d);H.log_message=lambda *a:None
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto(f'http://127.0.0.1:{srv.server_port}/anim.html');pg.evaluate('window.ready')
    if mode=='snaps':
        for tt in sys.argv[3].split(','):
            pg.evaluate(f'render({tt})');pg.screenshot(path=f'{sys.argv[4]}/t{float(tt):05.2f}.png')
    else:
        fps=30;dur=float(sys.argv[3])
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(int(round(dur*fps))):
            pg.evaluate(f'render({i/fps})');ff.stdin.write(pg.screenshot(type='jpeg',quality=93))
        ff.stdin.close();ff.wait()
    b.close()
