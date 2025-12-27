import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient, keepPreviousData } from '@tanstack/react-query';
import { courseService } from '../services/course.service';
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardHeader, CardTitle, CardContent, CardDescription, CardFooter } from "@/components/ui/card";
import { Loader2, Plus, Search, Trash2, Edit, BookOpen } from 'lucide-react';

export const CourseList: React.FC = () => {
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState('');
    const queryClient = useQueryClient();

    const { data, isLoading } = useQuery({
        queryKey: ['courses', page, search],
        queryFn: () => courseService.getCourses(page, 12, search),
        placeholderData: keepPreviousData
    });

    const deleteMutation = useMutation({
        mutationFn: courseService.deleteCourse,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['courses'] });
        }
    });

    const handleDelete = async (id: number) => {
        if (confirm('确认删除?')) {
            deleteMutation.mutate(id);
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div className="relative w-64">
                    <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input
                        placeholder="搜索课程..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        className="pl-8"
                        autoComplete="off"
                    />
                </div>
                <Button>
                    <Plus className="mr-2 h-4 w-4" /> 创建课程
                </Button>
            </div>

            {isLoading ? (
                <div className="flex justify-center py-20">
                    <Loader2 className="h-8 w-8 animate-spin text-primary" />
                </div>
            ) : data?.data.length === 0 ? (
                <div className="text-center py-20 text-muted-foreground">
                    暂无课程,请点击右上角创建。
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    {data?.data.map((course) => (
                        <Card key={course.id} className="hover:shadow-lg transition-shadow cursor-pointer group">
                            <CardHeader className="pb-2">
                                <div className="flex justify-between items-start">
                                    <div className="p-2 bg-blue-50 rounded-lg group-hover:bg-blue-100 transition-colors">
                                        <BookOpen className="h-5 w-5 text-primary" />
                                    </div>
                                    <span className="text-xs font-medium px-2 py-1 bg-gray-100 rounded-full text-gray-600">
                                        {course.course_code}
                                    </span>
                                </div>
                                <CardTitle className="mt-4 text-lg">{course.name}</CardTitle>
                                <CardDescription className="line-clamp-2 min-h-[40px]">
                                    {course.description || "暂无描述"}
                                </CardDescription>
                            </CardHeader>
                            <CardContent>
                                <div className="flex items-center text-sm text-gray-500 gap-4">
                                    <span>{course.term || "未设置学期"}</span>
                                    <span>{course.teacher_id ? "已分配教师" : "未分配教师"}</span>
                                </div>
                            </CardContent>
                            <CardFooter className="flex justify-end gap-2 border-t pt-4">
                                <Button variant="ghost" size="sm" onClick={() => { }}>
                                    <Edit className="h-4 w-4 text-gray-500" />
                                </Button>
                                <Button variant="ghost" size="sm" onClick={() => handleDelete(course.id)}>
                                    <Trash2 className="h-4 w-4 text-red-500" />
                                </Button>
                            </CardFooter>
                        </Card>
                    ))}
                </div>
            )}

            {/* Pagination Controls could create here */}
        </div>
    );
};
