export interface Assignment {
    id: number;
    title: string;
    description?: string;
    due_date?: string;
    course_id: number;
    created_at: string;
}

export interface CreateAssignmentDTO {
    title: string;
    description?: string;
    due_date?: string;
    course_id: number;
}

export interface UpdateAssignmentDTO {
    title?: string;
    description?: string;
    due_date?: string;
    course_id?: number;
}
