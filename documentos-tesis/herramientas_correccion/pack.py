import sys, os, zipfile
src, dst = sys.argv[1], sys.argv[2]
files=[]
for root,_,fs in os.walk(src):
    for f in fs:
        full=os.path.join(root,f); files.append(os.path.relpath(full,src).replace(os.sep,'/'))
files.sort(key=lambda x:(x!='[Content_Types].xml', x))
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(os.path.join(src,f), f)
print('ok', len(files))
