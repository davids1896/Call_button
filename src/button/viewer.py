from pathlib import Path
import base64, json

here = Path(__file__).resolve().parent
def publish(dest):
    template=(here/'viewer.html').read_text(encoding='utf-8')
    def load(filename):
        return (here/filename).read_text(encoding='utf-8')
    art=base64.b64encode((here.parent/'assets'/'original.jpg').read_bytes()).decode('ascii')
    result=(template.replace('/*LIBRARY*/','/*'+load('LICENSE.txt')+'*/\n'+load('three.min.js.txt'))
        .replace('/*SCENE*/', load('model.json')).replace('ISLAND_JPG',art))
    (dest/'椰岛按钮.html').write_text(result,encoding='utf-8')
    cap=json.loads(load('model.json'))['cap']
    tracing=load('tracing.html').replace('ISLAND_JPG',art).replace('CAP_D',f'{cap:g}').replace('IMG_W',f'{cap*.83:.2f}')
    (dest/'先试小样'/'椰岛描图.html').write_text(tracing,encoding='utf-8')

if __name__=='__main__':
    publish(here.parents[1]/'hardware'/'圆形版')
