import { useState } from 'react';
import { Download, RotateCcw, User, Activity, Brain } from 'lucide-react';
import type { AnalysisResult } from 'src/types';

interface ResultsViewProps {
    result: AnalysisResult;
    onReset: () => void;
}

type Tab = 'overview' | 'extracted' | 'ml' | 'recommendations' | 'json';

export function ResultsView({ result, onReset }: ResultsViewProps) {
    const [activeTab, setActiveTab] = useState<Tab>('overview');

    const downloadJSON = (data: any, filename: string) => {
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        a.click();
        URL.revokeObjectURL(url);
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="rounded-2xl shadow-lg p-6" style={{ backgroundColor: '#ffffff', border: '1px solid #947268' }}>
                <div className="flex items-center justify-between">
                    <div>
                        <h2 className="text-2xl font-semibold" style={{ color: '#310E10' }}>
                            Результаты анализа
                        </h2>
                        <p className="text-sm mt-1" style={{ color: '#45462A' }}>
                            Пациент ID: <span className="font-mono font-semibold" style={{ color: '#310E10' }}>{result.patient_id}</span>
                            {' • '}
                            Время обработки: <span className="font-semibold" style={{ color: '#310E10' }}>{result.processing_time.toFixed(2)}с</span>
                        </p>
                    </div>
                    <button
                        onClick={onReset}
                        className="flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors"
                        style={{ backgroundColor: '#947268', color: '#F4E3B2' }}
                        onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#74070E'}
                        onMouseLeave={(e) => e.currentTarget.style.backgroundColor = '#947268'}
                    >
                        <RotateCcw className="w-4 h-4" />
                        <span>Новый анализ</span>
                    </button>
                </div>
            </div>

            {/* Key Metrics */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <MetricCard
                    icon={User}
                    title="Пациент"
                    value={result.patient_id}
                    color="blue"
                />
                <MetricCard
                    icon={Brain}
                    title="Фенотип"
                    value={`Кластер ${result.phenotype.phenotype_cluster}`}
                    color="purple"
                />
                <MetricCard
                    icon={Activity}
                    title="Гипертензия"
                    value={`Стадия ${result.hypertensia.hypertensia_stage}`}
                    color="red"
                />
            </div>

            {/* Tabs */}
            <div className="rounded-2xl shadow-lg overflow-hidden" style={{ backgroundColor: '#ffffff', border: '1px solid #947268' }}>
                <div style={{ borderBottom: '1px solid #947268', backgroundColor: '#F4E3B2' }}>
                    <nav className="flex space-x-1 p-1">
                        {[
                            { id: 'overview' as Tab, label: 'Обзор' },
                            { id: 'extracted' as Tab, label: 'Извлеченные данные' },
                            { id: 'ml' as Tab, label: 'ML результаты' },
                            { id: 'recommendations' as Tab, label: 'Рекомендации' },
                            { id: 'json' as Tab, label: 'JSON' },
                        ].map((tab) => (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className="px-4 py-2 text-sm font-medium rounded-lg transition-colors"
                                style={activeTab === tab.id
                                    ? { backgroundColor: '#74070E', color: '#F4E3B2' }
                                    : { color: '#45462A', backgroundColor: 'transparent' }
                                }
                                onMouseEnter={(e) => {
                                    if (activeTab !== tab.id) {
                                        e.currentTarget.style.backgroundColor = '#947268';
                                        e.currentTarget.style.color = '#F4E3B2';
                                    }
                                }}
                                onMouseLeave={(e) => {
                                    if (activeTab !== tab.id) {
                                        e.currentTarget.style.backgroundColor = 'transparent';
                                        e.currentTarget.style.color = '#45462A';
                                    }
                                }}
                            >
                                {tab.label}
                            </button>
                        ))}
                    </nav>
                </div>

                <div className="p-6">
                    {activeTab === 'overview' && <OverviewTab result={result} />}
                    {activeTab === 'extracted' && <ExtractedTab data={result.extracted} />}
                    {activeTab === 'ml' && <MLTab result={result} />}
                    {activeTab === 'recommendations' && <RecommendationsTab recommendations={result.recommendations} />}
                    {activeTab === 'json' && <JSONTab data={result} />}
                </div>
            </div>

            {/* Download Buttons */}
            <div className="flex space-x-4">
                <button
                    onClick={() => downloadJSON(result.extracted, `patient_${result.patient_id}_extracted.json`)}
                    className="flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors"
                    style={{ backgroundColor: '#74070E', color: '#F4E3B2' }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#8B0A12'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = '#74070E'}
                >
                    <Download className="w-4 h-4" />
                    <span>Извлеченные данные</span>
                </button>
                <button
                    onClick={() => downloadJSON(result.recommendations, `patient_${result.patient_id}_recommendations.json`)}
                    className="flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors"
                    style={{ backgroundColor: '#45462A', color: '#F4E3B2' }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#5A5D3A'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = '#45462A'}
                >
                    <Download className="w-4 h-4" />
                    <span>Рекомендации</span>
                </button>
                <button
                    onClick={() => downloadJSON(result, `patient_${result.patient_id}_full.json`)}
                    className="flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors"
                    style={{ backgroundColor: '#947268', color: '#F4E3B2' }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#A6827A'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = '#947268'}
                >
                    <Download className="w-4 h-4" />
                    <span>Полный отчет</span>
                </button>
            </div>
        </div>
    );
}

function MetricCard({ icon: Icon, title, value, color }: any) {
    const colorMap: Record<string, { bg: string; icon: string }> = {
        blue: { bg: '#74070E', icon: '#F4E3B2' },
        purple: { bg: '#45462A', icon: '#F4E3B2' },
        red: { bg: '#947268', icon: '#F4E3B2' },
    };
    const cardColor = colorMap[color] || colorMap.blue;

    return (
        <div className="rounded-xl shadow p-6" style={{ backgroundColor: '#ffffff', border: '1px solid #947268' }}>
            <div className="flex items-center space-x-3">
                <div className="p-3 rounded-lg" style={{ backgroundColor: cardColor.bg }}>
                    <Icon className="w-6 h-6" style={{ color: cardColor.icon }} />
                </div>
                <div>
                    <p className="text-sm" style={{ color: '#45462A' }}>{title}</p>
                    <p className="text-xl font-bold" style={{ color: '#310E10' }}>{value}</p>
                </div>
            </div>
        </div>
    );
}

function OverviewTab({ result }: { result: AnalysisResult }) {
    return (
        <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
                <InfoItem label="ID пациента" value={result.patient_id} />
                <InfoItem label="Возраст" value={result.extracted.age || 'не указан'} />
                <InfoItem label="Пол" value={result.extracted.gender || 'не указан'} />
                <InfoItem label="Фенотип (кластер)" value={result.phenotype.phenotype_cluster} />
                <InfoItem label="Стадия гипертензии" value={result.hypertensia.hypertensia_stage} />
                <InfoItem label="Время обработки" value={`${result.processing_time.toFixed(2)}с`} />
            </div>
            {result.hypertensia.stage_proba && (
                <div className="mt-6">
                    <h4 className="text-sm font-medium text-gray-700 mb-2">Вероятности стадий гипертензии</h4>
                    <div className="space-y-2">
                        {result.hypertensia.stage_proba.map((prob, idx) => (
                            <div key={idx} className="flex items-center space-x-3">
                                <span className="text-sm text-gray-600 w-20">Стадия {idx}</span>
                                <div className="flex-1 h-4 bg-gray-200 rounded-full overflow-hidden">
                                    <div
                                        className="h-full bg-blue-600"
                                        style={{ width: `${(prob * 100).toFixed(1)}%` }}
                                    />
                                </div>
                                <span className="text-sm font-medium text-gray-900 w-12">{(prob * 100).toFixed(1)}%</span>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}

function ExtractedTab({ data }: { data: Record<string, any> }) {
    const [search, setSearch] = useState('');
    const entries = Object.entries(data).filter(([key]) =>
        key.toLowerCase().includes(search.toLowerCase())
    );

    return (
        <div className="space-y-4">
            <input
                type="text"
                placeholder="Поиск по полям..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <div className="max-h-96 overflow-y-auto">
                <table className="w-full text-sm">
                    <thead className="bg-gray-50 sticky top-0">
                        <tr>
                            <th className="px-4 py-2 text-left font-medium text-gray-700">Поле</th>
                            <th className="px-4 py-2 text-left font-medium text-gray-700">Значение</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-200">
                        {entries.map(([key, value]) => (
                            <tr key={key} className="hover:bg-gray-50">
                                <td className="px-4 py-2 font-mono text-gray-600">{key}</td>
                                <td className="px-4 py-2 text-gray-900">{String(value)}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

function MLTab({ result }: { result: AnalysisResult }) {
    return (
        <div className="space-y-6">
            <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Фенотипирование</h3>
                <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
                    {JSON.stringify(result.phenotype, null, 2)}
                </pre>
            </div>
            <div>
                <h3 className="text-lg font-semibold text-gray-800 mb-3">Гипертензия</h3>
                <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
                    {JSON.stringify(result.hypertensia, null, 2)}
                </pre>
            </div>
        </div>
    );
}

function renderRecValue(value: unknown) {
    if (value == null) return <span className="text-gray-400">—</span>;

    if (Array.isArray(value)) {
        return (
            <ul className="list-disc pl-5 space-y-2">
                {value.map((v, i) => (
                    <li key={i} className="text-gray-700">{String(v)}</li>
                ))}
            </ul>
        );
    }

    if (typeof value === "object") {
        // Handle objects - extract arrays and display them nicely
        const entries = Object.entries(value);
        
        return (
            <div className="space-y-4">
                {entries.map(([key, val]) => {
                    // Convert key to readable format (e.g., "key_findings" -> "Key Findings")
                    const readableKey = key
                        .split('_')
                        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
                        .join(' ');
                    
                    return (
                        <div key={key}>
                            {entries.length > 1 && (
                                <h4 className="font-semibold text-gray-800 mb-2" style={{ color: '#310E10' }}>
                                    {readableKey}:
                                </h4>
                            )}
                            {Array.isArray(val) ? (
                                <ul className="list-disc pl-5 space-y-2">
                                    {val.map((item, i) => (
                                        <li key={i} className="text-gray-700" style={{ color: '#45462A' }}>
                                            {String(item)}
                                        </li>
                                    ))}
                                </ul>
                            ) : typeof val === "object" && val !== null ? (
                                renderRecValue(val)
                            ) : (
                                <p className="text-gray-700 whitespace-pre-wrap" style={{ color: '#45462A' }}>
                                    {String(val)}
                                </p>
                            )}
                        </div>
                    );
                })}
            </div>
        );
    }

    return <span className="whitespace-pre-wrap text-gray-700" style={{ color: '#45462A' }}>{String(value)}</span>;
}


function RecommendationsTab({ recommendations }: { recommendations: AnalysisResult['recommendations'] }) {
    const sections = [
        { key: 'summary', title: 'Резюме', icon: '📋' },
        { key: 'cluster_description', title: 'Описание кластера', icon: '🔬' },
        { key: 'lifestyle', title: 'Образ жизни', icon: '🏃' },
        { key: 'monitoring', title: 'Мониторинг', icon: '📊' },
        { key: 'tests_to_discuss', title: 'Обсудить с врачом', icon: '🩺' },
        { key: 'doctor_questions', title: 'Вопросы врачу', icon: '❓' },
        { key: 'red_flags_urgent', title: 'Срочные симптомы', icon: '⚠️' },
    ];

    return (
        <div className="space-y-6">
            {sections.map((section) => {
                const value = recommendations[section.key as keyof typeof recommendations];
                // Skip rendering if value is null, undefined, or empty
                if (!value) return null;
                
                return (
                    <div key={section.key} className="border-l-4 pl-4" style={{ borderColor: '#947268' }}>
                        <h3 className="text-lg font-semibold mb-2" style={{ color: '#310E10' }}>
                            {section.icon} {section.title}
                        </h3>
                        <div style={{ color: '#45462A' }}>
                            {renderRecValue(value)}
                        </div>
                    </div>
                );
            })}
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mt-6">
                <p className="text-sm text-yellow-800">
                    <strong>Важно:</strong> {recommendations.disclaimer}
                </p>
            </div>
        </div>
    );
}

function JSONTab({ data }: { data: any }) {
    return (
        <div>
            <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm max-h-96 overflow-y-auto">
                {JSON.stringify(data, null, 2)}
            </pre>
        </div>
    );
}

function InfoItem({ label, value }: { label: string; value: any }) {
    return (
        <div>
            <p className="text-sm text-gray-600">{label}</p>
            <p className="text-base font-semibold text-gray-900">{String(value)}</p>
        </div>
    );
}