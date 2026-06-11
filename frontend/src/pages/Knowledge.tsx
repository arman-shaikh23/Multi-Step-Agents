import { useRef } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { Upload, FileText, Trash2, Database } from 'lucide-react';
import { api } from '../api/client';
import { TableSkeleton } from '../components/ui/LoadingSkeleton';
import EmptyState from '../components/ui/EmptyState';
import ErrorState from '../components/ui/ErrorState';

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function Knowledge() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const queryClient = useQueryClient();

  const { data: documents, isLoading, error, refetch } = useQuery({
    queryKey: ['documents'],
    queryFn: () => api.getDocuments(),
  });

  const { data: stats } = useQuery({
    queryKey: ['knowledge-stats'],
    queryFn: () => api.getKnowledgeStats(),
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => api.uploadDocument(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      queryClient.invalidateQueries({ queryKey: ['knowledge-stats'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.deleteDocument(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
      queryClient.invalidateQueries({ queryKey: ['knowledge-stats'] });
    },
  });

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) uploadMutation.mutate(file);
    e.target.value = '';
  };

  return (
    <div className="max-w-5xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Knowledge Base</h1>
        <p className="text-gray-500 dark:text-gray-400">
          Upload PDFs for RAG — text is chunked, embedded, and stored in ChromaDB
        </p>
      </div>

      {stats && (
        <div className="grid grid-cols-2 gap-4 mb-8">
          <div className="glass-card text-center">
            <p className="text-3xl font-bold text-brand-600">{stats.document_count}</p>
            <p className="text-sm text-gray-500">Documents</p>
          </div>
          <div className="glass-card text-center">
            <p className="text-3xl font-bold text-purple-600">{stats.chunk_count}</p>
            <p className="text-sm text-gray-500">Chunks in ChromaDB</p>
          </div>
        </div>
      )}

      <div
        onClick={() => fileInputRef.current?.click()}
        className="glass-card border-2 border-dashed border-brand-500/30 hover:border-brand-500/60 
                   cursor-pointer transition-all duration-300 text-center py-12 mb-8"
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          onChange={handleFileChange}
          className="hidden"
        />
        {uploadMutation.isPending ? (
          <div className="flex flex-col items-center gap-3">
            <div className="w-10 h-10 border-2 border-brand-500 border-t-transparent rounded-full animate-spin" />
            <p className="text-sm text-gray-500">Processing PDF...</p>
          </div>
        ) : (
          <>
            <Upload className="w-10 h-10 text-brand-500 mx-auto mb-4" />
            <p className="font-medium mb-1">Drop a PDF here or click to upload</p>
            <p className="text-sm text-gray-500">Max 10MB · PDF only</p>
          </>
        )}
        {uploadMutation.isError && (
          <p className="text-red-500 text-sm mt-3">{(uploadMutation.error as Error).message}</p>
        )}
      </div>

      {error && <ErrorState message={(error as Error).message} onRetry={() => refetch()} />}

      {isLoading ? (
        <TableSkeleton />
      ) : !documents?.length ? (
        <EmptyState
          icon={Database}
          title="No documents uploaded"
          description="Upload PDF files to enable RAG retrieval in the agent playground."
        />
      ) : (
        <div className="space-y-3">
          {documents.map((doc, i) => (
            <motion.div
              key={doc.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
              className="glass-card flex items-center justify-between"
            >
              <div className="flex items-center gap-4">
                <div className="p-3 rounded-xl bg-red-500/10">
                  <FileText className="w-6 h-6 text-red-500" />
                </div>
                <div>
                  <p className="font-medium">{doc.filename}</p>
                  <p className="text-sm text-gray-500">
                    {doc.chunk_count} chunks · {formatBytes(doc.size_bytes)} ·{' '}
                    {new Date(doc.uploaded_at).toLocaleDateString()}
                  </p>
                </div>
              </div>
              <button
                onClick={() => deleteMutation.mutate(doc.id)}
                className="p-2 rounded-lg hover:bg-red-500/10 text-gray-400 hover:text-red-500 transition-colors"
              >
                <Trash2 className="w-5 h-5" />
              </button>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
