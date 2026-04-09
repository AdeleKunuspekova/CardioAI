import { AlertTriangle } from "lucide-react";

export function DisclaimerBanner() {
    return (
        <div className="rounded-lg p-4 mb-6" style={{ backgroundColor: '#F4E3B2', border: '2px solid #947268' }}>
            <div className="flex items-start space-x-3">
                <AlertTriangle className="w-5 h-5 flex-shrink-0 mt-0.5" style={{ color: '#45462A' }} />
                <div>
                    <h3 className="text-sm font-medium mb-1" style={{ color: '#310E10' }}>
                        Образовательное назначение
                    </h3>
                    <p className="text-sm mt-1" style={{ color: '#45462A' }}>
                        Этот инструмент предназначен только для образовательных целей и не заменяет
                        профессиональную медицинскую консультацию, диагностику или лечение.
                        Всегда консультируйтесь с квалифицированным медицинским специалистом.
                    </p>
                </div>
            </div>
        </div>
    );
}