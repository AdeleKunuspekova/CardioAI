import { AlertCircle, X } from 'lucide-react';

interface ErrorBannerProps {
    message: string;
    onDismiss: () => void;
}

export function ErrorBanner({ message, onDismiss }: ErrorBannerProps) {
    return (
        <div className="rounded-lg p-4 mb-6" style={{ backgroundColor: '#F4E3B2', border: '2px solid #74070E' }}>
            <div className="flex items-start space-x-3">
                <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5" style={{ color: '#74070E' }} />
                <div className="flex-1">
                    <h3 className="text-sm font-medium mb-1" style={{ color: '#310E10' }}>Ошибка</h3>
                    <p className="text-sm mt-1" style={{ color: '#45462A' }}>{message}</p>
                </div>
                <button
                    onClick={onDismiss}
                    className="transition-colors rounded hover:bg-[#947268] p-1"
                    style={{ color: '#74070E' }}
                >
                    <X className="w-5 h-5" />
                </button>
            </div>
        </div>
    );
}