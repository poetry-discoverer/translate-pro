# run from site root: writes audio/manifest.js from audio/*.mp3 (clip id = file name) and pdf/*.pdf (lesson id = file name without extension)
import os,json,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a={os.path.basename(f)[:-4]:os.path.basename(f) for f in glob.glob(R+'/audio/*.mp3')}
p={os.path.basename(f)[:-4]:os.path.basename(f) for f in glob.glob(R+'/pdf/*.pdf')}
open(R+'/audio/manifest.js','w').write('window.AUDIO_MANIFEST='+json.dumps({'audio':a,'pdf':p})+';'); print(len(a),'clips',len(p),'pdfs')
