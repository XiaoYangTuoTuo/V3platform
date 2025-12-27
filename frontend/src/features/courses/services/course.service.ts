import api, { APIResponse } from '@/lib/api';
import { Course, CreateCourseDTO, UpdateCourseDTO } from '../types';

export const courseService = {
    getCourses: async (page = 1, limit = 10, query = ''): Promise<{ data: Course[], meta: any }> => {
        const response = await api.get<APIResponse<Course[]>>('/courses', {
            params: {
                skip: (page - 1) * limit,
                limit,
                q: query
            }
        });
        return { data: response.data.data, meta: response.data.meta };
    },

    createCourse: async (data: CreateCourseDTO): Promise<Course> => {
        const response = await api.post<APIResponse<Course>>('/courses', data);
        return response.data.data;
    },

    updateCourse: async (id: number, data: UpdateCourseDTO): Promise<Course> => {
        const response = await api.put<APIResponse<Course>>(`/courses/${id}`, data);
        return response.data.data;
    },

    deleteCourse: async (id: number): Promise<boolean> => {
        const response = await api.delete<APIResponse<boolean>>(`/courses/${id}`);
        return response.data.data;
    }
};
