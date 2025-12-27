import React from 'react';
import { StudentList } from '../features/students/components/StudentList';

export const Students: React.FC = () => {
    return (
        <div className="space-y-6">
            <div className="flex flex-col gap-2">
                <h1 className="text-3xl font-bold tracking-tight">学生管理</h1>
                <p className="text-muted-foreground">
                    管理系统中的学生信息,包含学号、班级等录入。
                </p>
            </div>
            <StudentList />
        </div>
    );
};
