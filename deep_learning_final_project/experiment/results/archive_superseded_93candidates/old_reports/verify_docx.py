import zipfile, os
path = r'D:\deep_learning\기말고사\report\compact_solar.docx'
with zipfile.ZipFile(path) as z:
    names = z.namelist()
    media = [n for n in names if n.startswith('word/media/')]
    print('media files:', media)
    print('total entries:', len(names))
for m in media:
    info = zipfile.ZipFile(path).getinfo(m)
    print(m, info.file_size)
