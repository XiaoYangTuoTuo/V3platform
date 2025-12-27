import api, { APIResponse } from '@/lib/api';
import { Student, CreateStudentDTO, UpdateStudentDTO } from '../types';

export const studentService = {
    getStudents: async (page = 1, limit = 10, query = ''): Promise<{ data: Student[], meta: any }> => {
        const response = await api.get<APIResponse<Student[]>>('/students', {
            params: {
                skip: (page - 1) * limit,
                limit,
                q: query
            }
        });
        return { data: response.data.data, meta: response.data.meta };
    },

    createStudent: async (data: CreateStudentDTO): Promise<Student> => {
        const response = await api.post<APIResponse<Student>>('/students', data);
        return response.data.data;
    },

    updateStudent: async (id: number, data: UpdateStudentDTO): Promise<Student> => {
        const response = await api.put<APIResponse<Student>>(`/students/${id}`, data);
        return response.data.data;
    },

    deleteStudent: async (id: number): Promise<boolean> => {
        const response = await api.delete<APIResponse<boolean>>(`/students/${id}`);
        return response.data.data;
    }
};
