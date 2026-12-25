"""Cross-check the open methods supplement for GMM parameter choices."""
import hashlib
import io
import re
import urllib.request
import zipfile
from pypdf import PdfReader

# CC BY 4.0: Prat, Taub & Yovel (2016), doi:10.1038/srep39419, supplement.
for url in ('https://pmc-oa-opendata.s3.amazonaws.com/PMC5178335.1/srep39419-s5.pdf',
            'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC5178335/supplementaryFiles',
            'https://static-content.springer-cdn.net/esm/art%3A10.1038%2Fsrep39419/MediaObjects/41598_2016_BFsrep39419_MOESM5_ESM.pdf'):
    try:
        with urllib.request.urlopen(url,timeout=45) as response:
            data=response.read(50000000)
        if data.startswith(b'PK'):
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                data=z.read(next(f for f in z.namelist() if f.endswith('srep39419-s5.pdf')))
        if not data.startswith(b'%PDF'):continue
        print('Supplement SHA256', hashlib.sha256(data).hexdigest())
        pdf=PdfReader(io.BytesIO(data))
        for i,page in enumerate(pdf.pages):
            content=' '.join(page.extract_text().split())
            # Short parameter snippets only. The published PDF is not redistributed.
            for m in re.finditer('relevance|adaptation coefficient|diagonal|covarianc|means only|parameter|adapted|mixture weight|fixed value|training iterations|MAP adaptation|maximum a posteriori|adaptation rate|16 Gaussian|weighting',content,re.I):
                print('Methods',i+1,content[max(0,m.start()-65):m.end()+80])
        break
    except Exception as e:
        print(str(e)[:120])
