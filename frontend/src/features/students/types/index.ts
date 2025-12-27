export interface Student {
    id: number;
    student_id: string;
    name: string;
    email?: string;
    class_name?: string;
    created_at: string;
}

export interface CreateStudentDTO {
    student_id: string;
    name: string;
    email?: string;
    class_name?: string;
}

export interface UpdateStudentDTO {
    name?: string;
    email?: string;
    class_name?: string;
}
