import { useState } from 'react';
import { FileUpload } from './components/FileUpload';
import { ProgressStepper } from './components/ProgressStepper';
import { ResultsView } from './components/ResultsView';
import { ErrorBanner } from './components/ErrorBanner';
import { DisclaimerBanner } from './components/DisclaimerBanner';
import { analyzeDocument } from './api/api';
import type { AnalysisResult } from './types';

type AnalysisStep = 'idle' | 'uploading' | 'extracting' | 'phenotyping' | 'hypertensia' | 'recommendations' | 'complete' | 'error';

function App() {
    const [currentStep, setCurrentStep] = useState<AnalysisStep>('idle');
    const [result, setResult] = useState<AnalysisResult | null>(null);
    const [error, setError] = useState<string | null>(null);

    const handleAnalyze = async (file: File, llmModel: string) => {
        setError(null);
        setResult(null);

        try {
            setCurrentStep('uploading');
            await new Promise(resolve => setTimeout(resolve, 500));

            setCurrentStep('extracting');
            await new Promise(resolve => setTimeout(resolve, 500));

            setCurrentStep('phenotyping');
            await new Promise(resolve => setTimeout(resolve, 500));

            setCurrentStep('hypertensia');
            await new Promise(resolve => setTimeout(resolve, 500));

            setCurrentStep('recommendations');

            const data = await analyzeDocument(file, llmModel);
            setResult(data);
            setCurrentStep('complete');

        } catch (err: any) {
            setError(err.message || 'An unexpected error occurred');
            setCurrentStep('error');
        }
    };

    const handleReset = () => {
        setCurrentStep('idle');
        setResult(null);
        setError(null);
    };

    return (
        <div className="min-h-screen" >
            <div className="container mx-auto px-4 py-8 max-w-7xl">
                {/* Header */}
                <header className="mb-8 text-center">
                    <h1 className="text-6xl font-bold mb-2" style={{ color: '#ffffff' }}>
                        Кардиологический AI-ассистент
                    </h1>
                    <p style={{ color: '#45462A' }}>
                        Анализ кардиологических консультаций с использованием машинного обучения
                    </p>
                </header>

                <DisclaimerBanner />

                {/* Error Banner */}
                {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}

                {/* Main Content */}
                <div className="space-y-6">
                    {/* Upload Section */}
                    {currentStep === 'idle' && (
                        <div className="rounded-2xl shadow-lg p-8" style={{ backgroundColor: '#ffffff', border: '1px solid #947268' }}>
                            <FileUpload onAnalyze={handleAnalyze} />
                        </div>
                    )}

                    {/* Progress Section */}
                    {currentStep !== 'idle' && currentStep !== 'error' && (
                        <div className="rounded-2xl shadow-lg p-8" style={{ backgroundColor: '#ffffff', border: '1px solid #947268' }}>
                            <ProgressStepper currentStep={currentStep} />
                        </div>
                    )}

                    {/* Results Section */}
                    {result && currentStep === 'complete' && (
                        <ResultsView result={result} onReset={handleReset} />
                    )}
                </div>

                {/* Footer */}
                <footer className="mt-12 text-center text-sm" style={{ color: '#45462A' }}>
                    <p>Cardiology AI Agent v1.0.0 | Разработано для образовательных целей</p>
                </footer>
            </div>
        </div>
    );
}

export default App;