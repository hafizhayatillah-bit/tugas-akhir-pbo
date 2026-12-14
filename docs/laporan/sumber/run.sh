set -e
S=/root/.claude/skills/synced/1db2d44e-7859-4f55-9c47-0219d5d0efc3_df9b236e-1d9f-49bb-88fc-7cc0acebe0f7/docx/scripts/office/soffice.py
export NODE_PATH=/opt/node-tools/node_modules
rm -f pass*.pdf
node build.js pass1.docx >/dev/null; zip -d pass1.docx '*/' >/dev/null 2>&1 || true
timeout 180 python3 $S --headless --convert-to pdf pass1.docx >/dev/null 2>&1
python3 halaman.py pass1.pdf pass1.entri.json hal.json
node build.js pass2.docx hal.json >/dev/null; zip -d pass2.docx '*/' >/dev/null 2>&1 || true
timeout 180 python3 $S --headless --convert-to pdf pass2.docx >/dev/null 2>&1
python3 halaman.py pass2.pdf pass2.entri.json hal2.json
cmp -s hal.json hal2.json && echo "nomor halaman stabil" || echo "BERUBAH"
pdfinfo pass2.pdf | grep Pages
rm -f pg-*.jpg; pdftoppm -jpeg -r 60 pass2.pdf pg
python3 -c "
from PIL import Image
import glob
fs=sorted(glob.glob('pg-*.jpg'))
for k in range(0,len(fs),12):
    ims=[Image.open(f) for f in fs[k:k+12]]
    w,h=ims[0].size; S=Image.new('RGB',(w*6,h*2),'white')
    for i,im in enumerate(ims): S.paste(im,((i%6)*w,(i//6)*h))
    S.save(f'sheet{k//12}.jpg',quality=80)
print(len(fs))"
