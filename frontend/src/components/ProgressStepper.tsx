import { Upload, FileSearch, Brain, Activity, MessageSquare, CheckCircle } from 'lucide-react';

type AnalysisStep = 'uploading' | 'extracting' | 'phenotyping' | 'hypertensia' | 'recommendations' | 'complete';

interface ProgressStepperProps {
    currentStep: AnalysisStep;
}

const steps = [
    { id: 'uploading', label: 'Загрузка', icon: Upload },
    { id: 'extracting', label: 'Извлечение данных', icon: FileSearch },
    { id: 'phenotyping', label: 'Фенотипирование', icon: Brain },
    { id: 'hypertensia', label: 'Стадия гипертензии', icon: Activity },
    { id: 'recommendations', label: 'Рекомендации', icon: MessageSquare },
    { id: 'complete', label: 'Завершено', icon: CheckCircle },
];

export function ProgressStepper({ currentStep }: ProgressStepperProps) {
    const currentIndex = steps.findIndex(s => s.id === currentStep);

    return (
        <div className="space-y-6">
            <h2 className="text-2xl font-semibold" style={{ color: '#310E10' }}>
                Обработка документа...
            </h2>

            <div className="relative">
                {/* Progress Bar */}
                <div className="absolute top-5 left-0 w-full h-1 rounded" style={{ backgroundColor: '#947268' }}>
                    <div
                        className="h-full rounded transition-all duration-500"
                        style={{ 
                            width: `${((currentIndex + 1) / steps.length) * 100}%`,
                            backgroundColor: '#74070E'
                        }}
                    />
                </div>

                {/* Steps */}
                <div className="relative flex justify-between">
                    {steps.map((step, index) => {
                        const Icon = step.icon;
                        const isActive = index === currentIndex;
                        const isCompleted = index < currentIndex;

                        return (
                            <div
                                key={step.id}
                                className="flex flex-col items-center space-y-2"
                            >
                                <div
                                    className={`w-10 h-10 rounded-full flex items-center justify-center transition-all ${isActive ? 'scale-110 shadow-lg' : ''}`}
                                    style={{
                                        backgroundColor: isActive ? '#74070E' : isCompleted ? '#45462A' : '#947268',
                                        color: '#F4E3B2'
                                    }}
                                >
                                    {isActive ? (
                                        <div className="animate-pulse">
                                            <Icon className="w-5 h-5" />
                                        </div>
                                    ) : (
                                        <Icon className="w-5 h-5" />
                                    )}
                                </div>
                                <span
                                    className="text-xs font-medium text-center max-w-[80px]"
                                    style={{ color: isActive || isCompleted ? '#310E10' : '#947268' }}
                                >
                                    {step.label}
                                </span>
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* Current Step Info */}
            <div className="mt-8 text-center rounded-lg p-4" style={{ backgroundColor: '#F4E3B2', border: '1px solid #947268' }}>
                <p style={{ color: '#45462A' }}>
                    {currentIndex >= 0 && currentIndex < steps.length && (
                        <>Текущий этап: <span className="font-semibold" style={{ color: '#310E10' }}>{steps[currentIndex].label}</span></>
                    )}
                </p>
            </div>
        </div>
    );
}