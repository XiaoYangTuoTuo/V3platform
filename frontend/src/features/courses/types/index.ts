export interface Course {
    id: number;
    course_code: string;
    name: string;
    description?: string;
    term?: string;
    teacher_id?: number;
    created_at: string;
}

export interface CreateCourseDTO {
    course_code: string;
    name: string;
    description?: string;
    term?: string;
    teacher_id?: number;
}

export interface UpdateCourseDTO {
    name?: string;
    description?: string;
    term?: string;
    teacher_id?: number;
}
