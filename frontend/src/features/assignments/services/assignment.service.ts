import api, { APIResponse } from '@/lib/api';
import { Assignment, CreateAssignmentDTO, UpdateAssignmentDTO } from '../types';

export const assignmentService = {
    getAssignments: async (page = 1, limit = 10, query = '', courseId?: number): Promise<{ data: Assignment[], meta: any }> => {
        const response = await api.get<APIResponse<Assignment[]>>('/assignments', {
            params: {
                skip: (page - 1) * limit,
                limit,
                q: query,
                course_id: courseId
            }
        });
        return { data: response.data.data, meta: response.data.meta };
    },

    createAssignment: async (data: CreateAssignmentDTO): Promise<Assignment> => {
        const response = await api.post<APIResponse<Assignment>>('/assignments', data);
        return response.data.data;
    },

    updateAssignment: async (id: number, data: UpdateAssignmentDTO): Promise<Assignment> => {
        const response = await api.put<APIResponse<Assignment>>(`/assignments/${id}`, data);
        return response.data.data;
    },

    deleteAssignment: async (id: number): Promise<boolean> => {
        const response = await api.delete<APIResponse<boolean>>(`/assignments/${id}`);
        return response.data.data;
    }
};
