import React from 'react';
import { CourseList } from '../features/courses/components/CourseList';

export const Courses: React.FC = () => {
    return (
        <div className="space-y-6">
            <div className="flex flex-col gap-2">
                <h1 className="text-3xl font-bold tracking-tight">课程管理</h1>
                <p className="text-muted-foreground">
                    管理所有教学课程,支持创建、编辑及查看课程详情。
                </p>
            </div>
            <CourseList />
        </div>
    );
};
