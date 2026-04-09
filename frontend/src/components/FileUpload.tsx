import { useState } from 'react';
import { Upload, FileText } from 'lucide-react';

interface FileUploadProps {
    onAnalyze: (file: File, llmModel: string) => void;
}

export function FileUpload({ onAnalyze }: FileUploadProps) {
    const [selectedFile, setSelectedFile] = useState<File | null>(null);
    const [llmModel, setLlmModel] = useState('gpt-4o-mini');
    const [dragActive, setDragActive] = useState(false);

    const handleDrag = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            const file = e.dataTransfer.files[0];
            if (file.name.endsWith('.docx')) {
                setSelectedFile(file);
            } else {
                alert('Пожалуйста, загрузите файл .docx');
            }
        }
    };

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        if (e.target.files && e.target.files[0]) {
            setSelectedFile(e.target.files[0]);
        }
    };

    const handleSubmit = () => {
        if (selectedFile) {
            onAnalyze(selectedFile, llmModel);
        }
    };

    return (
        <div className="space-y-6">
            <div>
                <h2 className="text-2xl font-semibold mb-4" style={{ color: '#310E10' }}>
                    Загрузка консультации
                </h2>

                {/* File Drop Zone */}
                <div
                    className={`relative border-2 border-dashed rounded-xl p-8 text-center transition-all ${dragActive
                            ? 'border-[#74070E]'
                            : 'hover:border-[#947268]'
                        }`}
                    style={{
                        backgroundColor: dragActive ? '#F4E3B2' : 'transparent',
                        borderColor: dragActive ? '#74070E' : '#947268'
                    }}
                    onDragEnter={handleDrag}
                    onDragLeave={handleDrag}
                    onDragOver={handleDrag}
                    onDrop={handleDrop}
                >
                    <input
                        type="file"
                        accept=".docx"
                        onChange={handleFileChange}
                        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    />

                    <div className="flex flex-col items-center space-y-3">
                        <div className="p-4 rounded-full" style={{ backgroundColor: '#74070E' }}>
                            <Upload className="w-8 h-8" style={{ color: '#F4E3B2' }} />
                        </div>

                        {selectedFile ? (
                            <div className="flex items-center space-x-2" style={{ color: '#45462A' }}>
                                <FileText className="w-5 h-5" />
                                <span className="font-medium">{selectedFile.name}</span>
                            </div>
                        ) : (
                            <>
                                <p className="text-lg font-medium" style={{ color: '#310E10' }}>
                                    Перетащите файл .docx сюда
                                </p>
                                <p className="text-sm" style={{ color: '#45462A' }}>
                                    или нажмите для выбора файла
                                </p>
                            </>
                        )}
                    </div>
                </div>
            </div>

            {/* Model Selection */}
            <div>
                <label className="block text-sm font-medium mb-2" style={{ color: '#310E10' }}>
                    Модель LLM
                </label>
                <select
                    value={llmModel}
                    onChange={(e) => setLlmModel(e.target.value)}
                    className="w-full px-4 py-2 rounded-lg focus:ring-2 focus:ring-[#74070E] focus:border-transparent"
                    style={{ 
                        border: '1px solid #947268',
                        backgroundColor: '#ffffff',
                        color: '#310E10'
                    }}
                >
                    <option value="gpt-4o-mini">GPT-4O Mini (быстрая)</option>
                    <option value="gpt-4o">GPT-4O (точная)</option>
                    <option value="gpt-4-turbo">GPT-4 Turbo</option>
                </select>
            </div>

            {/* Submit Button */}
            <button
                onClick={handleSubmit}
                disabled={!selectedFile}
                className="w-full py-3 px-6 font-medium rounded-lg transition-colors disabled:cursor-not-allowed"
                style={{
                    backgroundColor: !selectedFile ? '#947268' : '#74070E',
                    color: '#F4E3B2'
                }}
                onMouseEnter={(e) => {
                    if (selectedFile) {
                        e.currentTarget.style.backgroundColor = '#8B0A12';
                    }
                }}
                onMouseLeave={(e) => {
                    if (selectedFile) {
                        e.currentTarget.style.backgroundColor = '#74070E';
                    }
                }}
            >
                Начать анализ
            </button>
        </div>
    );
}