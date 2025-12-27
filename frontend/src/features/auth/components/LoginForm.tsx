import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Loader2 } from 'lucide-react';
import { LoginDTO } from '../types';

export const LoginForm: React.FC = () => {
    const { login } = useAuth();
    const [error, setError] = useState<string | null>(null);
    const [isLoading, setIsLoading] = useState(false);

    const { register, handleSubmit, formState: { errors } } = useForm<LoginDTO>();

    const onSubmit = async (data: LoginDTO) => {
        setError(null);
        setIsLoading(true);
        try {
            await login(data.username, data.password);
            // specific navigation is handled in AuthContext or Login Page
        } catch (err: any) {
            setError(err.message || '登录失败');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <Card className="w-full max-w-md mx-auto shadow-lg border-indigo-100" style={{ backgroundColor: '#FFFFFF' }}>
            <CardHeader className="space-y-1" style={{ color: '#2C2C2C' }}>
                <CardTitle className="text-2xl font-bold text-center" style={{ color: '#2C2C2C' }}>系统登录</CardTitle>
                <CardDescription className="text-center" style={{ color: '#6B7280' }}>
                    请输入您的账号和密码
                </CardDescription>
            </CardHeader>
            <CardContent>
                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                    {error && (
                        <Alert variant="destructive">
                            <AlertDescription>{error}</AlertDescription>
                        </Alert>
                    )}

                    <div className="space-y-2">
                        <Label htmlFor="username" style={{ color: '#2C2C2C' }}>用户名</Label>
                        <Input
                            id="username"
                            placeholder="请输入用户名"
                            {...register('username', { required: '用户名不能为空' })}
                            disabled={isLoading}
                            className="focus-visible:ring-0"
                            style={{ 
                              backgroundColor: '#FFFFFF', 
                              color: '#2C2C2C',
                              border: '2px solid #6366F1',
                              outline: 'none'
                            }}
                            onFocus={(e) => e.target.style.borderColor = '#4F46E5'}
                            onBlur={(e) => e.target.style.borderColor = '#6366F1'}
                        />
                        {errors.username && (
                            <p className="text-sm text-red-500">{errors.username.message}</p>
                        )}
                    </div>

                    <div className="space-y-2">
                        <Label htmlFor="password" style={{ color: '#2C2C2C' }}>密码</Label>
                        <Input
                            id="password"
                            type="password"
                            placeholder="请输入密码"
                            {...register('password', { required: '密码不能为空' })}
                            disabled={isLoading}
                            className="focus-visible:ring-0"
                            style={{ 
                              backgroundColor: '#FFFFFF', 
                              color: '#2C2C2C',
                              border: '2px solid #6366F1',
                              outline: 'none'
                            }}
                            onFocus={(e) => e.target.style.borderColor = '#4F46E5'}
                            onBlur={(e) => e.target.style.borderColor = '#6366F1'}
                        />
                        {errors.password && (
                            <p className="text-sm text-red-500">{errors.password.message}</p>
                        )}
                    </div>

                    <Button type="submit" className="w-full" disabled={isLoading}>
                        {isLoading ? (
                            <>
                                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                登录中...
                            </>
                        ) : (
                            '登录'
                        )}
                    </Button>
                </form>
            </CardContent>
            <CardFooter className="flex justify-center text-sm" style={{ color: '#6B7280' }}>
                未注册账号请联系管理员
            </CardFooter>
        </Card>
    );
};
