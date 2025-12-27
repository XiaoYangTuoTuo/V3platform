import React from 'react';
import { AssignmentList } from '../features/assignments/components/AssignmentList';

export const Assignments: React.FC = () => {
    return (
        <div className="space-y-6">
            <div className="flex flex-col gap-2">
                <h1 className="text-3xl font-bold tracking-tight">作业管理</h1>
                <p className="text-muted-foreground">
                    发布与管理课程作业,进行在线批改与成绩录入。
                </p>
            </div>
            <AssignmentList />
        </div>
    );
};
