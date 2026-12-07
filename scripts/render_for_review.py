"""Render PDF pages and build contact sheets for visual QA only."""
from pathlib import Path

import pymupdf as fitz
from PIL import Image, ImageOps, ImageDraw


def contact_sheet(paths, output, columns=4, thumb=(320, 180)):
    images=[]
    for path in paths:
        image=Image.open(path).convert("RGB")
        image.thumbnail(thumb)
        canvas=Image.new("RGB", thumb, "white")
        canvas.paste(image, ((thumb[0]-image.width)//2,(thumb[1]-image.height)//2))
        ImageDraw.Draw(canvas).text((8,8), path.stem, fill="black")
        images.append(canvas)
    rows=(len(images)+columns-1)//columns
    sheet=Image.new("RGB",(columns*thumb[0],rows*thumb[1]),"#d9e2ea")
    for i,image in enumerate(images): sheet.paste(image,((i%columns)*thumb[0],(i//columns)*thumb[1]))
    sheet.save(output)


pdf=Path("reports/SkySense_Climate_Intelligence_Report.pdf")
pdf_dir=Path(".pdf-review"); pdf_dir.mkdir(exist_ok=True)
doc=fitz.open(pdf)
pdf_pages=[]
for i,page in enumerate(doc):
    pix=page.get_pixmap(matrix=fitz.Matrix(1.7,1.7),alpha=False)
    path=pdf_dir/f"page-{i+1:02d}.png"; pix.save(path); pdf_pages.append(path)
(pdf_dir/"extracted_text.txt").write_text("\n\n".join(page.get_text() for page in doc),encoding="utf-8")
contact_sheet(pdf_pages,pdf_dir/"contact-sheet.png",columns=3,thumb=(340,480))

slides=sorted(Path(".presentation-build/final-render").glob("slide-*.png"))
contact_sheet(slides,Path(".presentation-build/final-contact-sheet.png"),columns=4,thumb=(320,180))
print(f"Rendered {len(pdf_pages)} PDF pages and {len(slides)} slides")
