import React, { useState, useCallback, useMemo } from 'react';
import { useQuery, useMutation, useQueryClient, keepPreviousData } from '@tanstack/react-query';
import { studentService } from '../services/student.service';
import {
    Table, TableBody, TableCell, TableHead, TableHeader, TableRow,
} from "@/components/ui/table";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Loader2, Plus, Search, Trash2, Edit } from 'lucide-react';

// 优化: 使用React.memo避免不必要的重渲染
const StudentRow = React.memo<{
    student: any;
    onDelete: (id: number) => void;
}>(({ student, onDelete }) => (
    <TableRow>
        <TableCell>{student.id}</TableCell>
        <TableCell>{student.student_id}</TableCell>
        <TableCell className="font-medium">{student.name}</TableCell>
        <TableCell>{student.class_name}</TableCell>
        <TableCell className="text-right">
            <Button variant="ghost" size="icon">
                <Edit className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="icon" onClick={() => onDelete(student.id)}>
                <Trash2 className="h-4 w-4 text-red-500" />
            </Button>
        </TableCell>
    </TableRow>
));

StudentRow.displayName = 'StudentRow';

export const StudentList: React.FC = () => {
    const [page, setPage] = useState(1);
    const [search, setSearch] = useState('');
    const queryClient = useQueryClient();

    const { data, isLoading } = useQuery({
        queryKey: ['students', page, search],
        queryFn: () => studentService.getStudents(page, 10, search),
        placeholderData: keepPreviousData
    });

    const deleteMutation = useMutation({
        mutationFn: studentService.deleteStudent,
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['students'] });
        }
    });

    // 优化: 使用useCallback稳定回调函数引用
    const handleDelete = useCallback(async (id: number) => {
        if (confirm('确认删除?')) {
            deleteMutation.mutate(id);
        }
    }, [deleteMutation]);

    const handleSearchChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
        setSearch(e.target.value);
        setPage(1); // 重置页码
    }, []);

    // 优化: 缓存students数据
    const students = useMemo(() => data?.data || [], [data?.data]);

    return (
        <div className="space-y-4">
            <div className="flex justify-between items-center">
                <div className="relative w-64">
                    <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                    <Input
                        placeholder="搜索学生..."
                        value={search}
                        onChange={handleSearchChange}
                        className="pl-8"
                        autoComplete="off"
                    />
                </div>
                <Button>
                    <Plus className="mr-2 h-4 w-4" /> 添加学生
                </Button>
            </div>

            <div className="rounded-md border bg-white">
                <Table>
                    <TableHeader>
                        <TableRow>
                            <TableHead>编号</TableHead>
                            <TableHead>学号</TableHead>
                            <TableHead>姓名</TableHead>
                            <TableHead>班级</TableHead>
                            <TableHead className="text-right">操作</TableHead>
                        </TableRow>
                    </TableHeader>
                    <TableBody>
                        {isLoading ? (
                            <TableRow>
                                <TableCell colSpan={5} className="h-24 text-center">
                                    <Loader2 className="mx-auto h-6 w-6 animate-spin" />
                                </TableCell>
                            </TableRow>
                        ) : students.length === 0 ? (
                            <TableRow>
                                <TableCell colSpan={5} className="h-24 text-center">
                                    暂无数据
                                </TableCell>
                            </TableRow>
                        ) : (
                            students.map((student) => (
                                <StudentRow 
                                    key={student.id} 
                                    student={student} 
                                    onDelete={handleDelete}
                                />
                            ))
                        )}
                    </TableBody>
                </Table>
            </div>

            {/* Pagination Controls could create here */}
        </div>
    );
};
