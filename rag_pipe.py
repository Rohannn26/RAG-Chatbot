import os
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import Chroma
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.llms import Ollama
from langchain.chains import RetrievalQA

class RAG:
    def __init__(self, 
                 persist_directory="./chroma_db",
                 document_path="D:\local-rag-master\local-rag-master\gbs_employee_handbook.pdf"):
        """Initialize the RAG system with document path hardcoded."""
        self.persist_directory = persist_directory
        self.document_path = document_path
        
        # Ensure persistence directory exists
        if not os.path.exists(persist_directory):
            os.makedirs(persist_directory)
        
        # Initialize with smaller model for embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}  # Force CPU to save memory
        )
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )
        
        # Check if vector store exists
        if os.path.exists(persist_directory) and len(os.listdir(persist_directory)) > 0:
            # Load existing vector store
            print("Loading existing vector store...")
            self.db = Chroma(
                persist_directory=persist_directory,
                embedding_function=self.embeddings
            )
        else:
            # Create new vector store and ingest documents
            print("Creating new vector store and ingesting documents...")
            self.db = Chroma(
                persist_directory=persist_directory,
                embedding_function=self.embeddings
            )
            self._ingest_document()
        
        # Initialize retriever
        self.retriever = self.db.as_retriever(search_kwargs={"k": 2})
        
        # Initialize LLM
        self.llm = Ollama(
            model="deepseek-r1:1.5b",
            temperature=0.5,
            #model_kwargs={'dtype': 'fp16'}
            
        )
        
        # Create RetrievalQA chain
        self.chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=False
        )
    
    def _ingest_document(self):
        """Ingest the document specified in the initialization."""
        try:
            # Check file exists and is PDF
            if not os.path.exists(self.document_path) or not self.document_path.lower().endswith('.pdf'):
                print(f"Error: {self.document_path} not found or not a PDF")
                return
            
            print(f"Processing {self.document_path}...")
            
            # Load PDF
            loader = PyPDFLoader(self.document_path)
            documents = loader.load()
            
            # Split into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            # Process in smaller batches to reduce memory usage
            batch_size = 10
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i+batch_size]
                self.db.add_documents(batch)
                print(f"Added batch {i//batch_size + 1}/{(len(chunks)-1)//batch_size + 1}")
            
            # Persist the database
            self.db.persist()
            print("Database persisted successfully")
            
        except Exception as e:
            print(f"Error processing document: {e}")
    
    def ask(self, query):
        try:
        # Run query
            return self.chain.run(query)
        except Exception as e:
            return f"Error processing query: {e}"