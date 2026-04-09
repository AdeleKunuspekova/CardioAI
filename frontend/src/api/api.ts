import axios from 'axios';
import type { AnalysisResult, ApiError } from 'src/types';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    timeout: 120000, // 2 minutes timeout for LLM calls
});

export const analyzeDocument = async (
    file: File,
    llmModel: string = 'gpt-4o-mini'
): Promise<AnalysisResult> => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('llm_model', llmModel);

    try {
        const response = await api.post<AnalysisResult>('/api/run', formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            },
        });
        return response.data;
    } catch (error: any) {
        if (axios.isAxiosError(error)) {
            const apiError = error.response?.data as ApiError;
            throw new Error(apiError?.detail || 'Failed to analyze document');
        }
        throw error;
    }
};

export const checkHealth = async (): Promise<{ status: string; message: string }> => {
    const response = await api.get('/health');
    return response.data;
};