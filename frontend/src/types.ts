export interface AnalysisResult {
    patient_id: string;
    extracted: Record<string, any>;
    phenotype: {
        patient_id: string;
        phenotype_cluster: number;
        rows_used: number[];
    };
    hypertensia: {
        patient_id: string;
        hypertensia_stage: number;
        stage_proba?: number[];
        rows_used: number[];
    };
    recommendations: {
        summary: string;
        lifestyle: string;
        monitoring: string;
        tests_to_discuss: string;
        cluster_description?: string;
        doctor_questions: string;
        red_flags_urgent: string;
        disclaimer: string;
    };
    processing_time: number;
    request_id: string;
}

export interface ApiError {
    detail: string;
}