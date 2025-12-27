import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient, keepPreviousData } from '@tanstack/react-query';
import { assignmentService } from '../services/assignment.service';
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardHeader, CardTitle, CardContent, CardDescription, CardFooter } from "@/components/ui/card";
import { Loader2, Plus, Search, Trash2, Edit, FileText, Calendar } from 'lucide-react';
import { formatDate } from '@/lib/utils'; // We might need to implement this util

export const AssignmentList: React.FC = () => {
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState('');
    const queryClient = useQueryClient();

    const { data, isLoading } = useQuery({
        queryKey: ['assignments', page, search],
        queryFn: () => assignmentService.getAssignments(page, 12, search),
        placeholderData: keepPreviousData
    });

    const deleteMutation = useMutation({
        mutationFn: assignmentService.deleteAssignment,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['assignments'] });
        }
    });

    const handleDelete = async (id: number) => {
        if (confirm('确认删除此作业?')) {
            deleteMutation.mutate(id);
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex justify-between items-center">
                <div className="relative w-64">
                    <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input
                        placeholder="搜索作业..."
                        value={search}
                        onChange={(e) => setSearch(e.target.value)}
                        className="pl-8"
                        autoComplete="off"
                    />
                </div>
                <Button>
                    <Plus className="mr-2 h-4 w-4" /> 发布作业
                </Button>
            </div>

            {isLoading ? (
                <div className="flex justify-center py-20">
                    <Loader2 className="h-8 w-8 animate-spin text-primary" />
                </div>
            ) : data?.data.length === 0 ? (
                <div className="text-center py-20 text-muted-foreground">
                    暂无作业
                </div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {data?.data.map((assignment) => (
                        <Card key={assignment.id} className="hover:border-primary/50 transition-colors">
                            <CardHeader>
                                <div className="flex justify-between items-start">
                                    <div className="flex items-center gap-2">
                                        <div className="p-2 bg-purple-50 rounded-full text-purple-600">
                                            <FileText className="h-4 w-4" />
                                        </div>
                                        <div>
                                            <CardTitle className="text-lg">{assignment.title}</CardTitle>
                                            <CardDescription className="text-xs">编号: {assignment.id}</CardDescription>
                                        </div>
                                    </div>
                                    {assignment.due_date && (
                                        <div className="flex items-center text-xs text-red-500 bg-red-50 px-2 py-1 rounded">
                                            <Calendar className="mr-1 h-3 w-3" />
                                            截止: {new Date(assignment.due_date).toLocaleDateString()}
                                        </div>
                                    )}
                                </div>
                            </CardHeader>
                            <CardContent>
                                <p className="text-sm text-gray-500 line-clamp-2">
                                    {assignment.description || "暂无描述"}
                                </p>
                            </CardContent>
                            <CardFooter className="flex justify-end gap-2 border-t pt-4">
                                <Button variant="outline" size="sm">批改</Button>
                                <Button variant="ghost" size="icon" onClick={() => { }}>
                                    <Edit className="h-4 w-4 text-gray-400" />
                                </Button>
                                <Button variant="ghost" size="icon" onClick={() => handleDelete(assignment.id)}>
                                    <Trash2 className="h-4 w-4 text-red-400" />
                                </Button>
                            </CardFooter>
                        </Card>
                    ))}
                </div>
            )}
        </div>
    );
};
