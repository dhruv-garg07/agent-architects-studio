import os
import chromadb
  
client = chromadb.CloudClient(
  api_key=os.environ.get('CHROMA_API_KEY'),
  tenant='7c375d9e-5a3d-4733-8c91-85aeb2020fb1',
  database='themanproject_DB'
)