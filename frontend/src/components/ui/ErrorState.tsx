import { AlertCircle, RefreshCw } from 'lucide-react';

interface ErrorStateProps {
  message: string;
  onRetry?: () => void;
}

export default function ErrorState({ message, onRetry }: ErrorStateProps) {
  return (
    <div className="glass-card border-red-500/20 bg-red-500/5">
      <div className="flex items-start gap-4">
        <AlertCircle className="w-6 h-6 text-red-500 flex-shrink-0 mt-0.5" />
        <div className="flex-1">
          <h3 className="font-semibold text-red-600 dark:text-red-400 mb-1">Something went wrong</h3>
          <p className="text-sm text-gray-600 dark:text-gray-400">{message}</p>
          {onRetry && (
            <button onClick={onRetry} className="btn-secondary mt-4 text-sm">
              <RefreshCw className="w-4 h-4" />
              Try again
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
