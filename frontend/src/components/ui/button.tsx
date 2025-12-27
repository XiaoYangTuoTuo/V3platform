import * as React from "react"
import { Slot } from "@radix-ui/react-slot"
import { cva, type VariantProps } from "class-variance-authority"
import { cn } from "@/lib/utils"

const buttonVariants = cva(
    "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50",
    {
        variants: {
            variant: {
                default: "bg-primary text-primary-foreground hover:bg-primary/90 shadow-md",
                destructive:
                    "bg-destructive text-destructive-foreground hover:bg-destructive/90",
                outline:
                    "border-2 border-indigo-200 bg-background hover:bg-indigo-50 hover:border-indigo-300 hover:text-indigo-700",
                secondary:
                    "bg-indigo-100 text-indigo-800 hover:bg-indigo-200 hover:text-indigo-900",
                ghost: "hover:bg-indigo-50 hover:text-indigo-700",
                link: "text-indigo-600 underline-offset-4 hover:underline hover:text-indigo-700",
            },
            size: {
                default: "h-11 px-4 py-2 min-h-[44px] min-w-[44px]", // 最小44px触摸目标
                sm: "h-10 rounded-md px-3 min-h-[44px] min-w-[44px]",
                lg: "h-12 rounded-md px-8 min-h-[44px]",
                icon: "h-11 w-11 min-h-[44px] min-w-[44px]", // 图标按钮也至少44px
            },
        },
        defaultVariants: {
            variant: "default",
            size: "default",
        },
    }
)

export interface ButtonProps
    extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
    asChild?: boolean
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
    ({ className, variant, size, asChild = false, ...props }, ref) => {
        const Comp = asChild ? Slot : "button"
        return (
            <Comp
                className={cn(buttonVariants({ variant, size, className }))}
                ref={ref}
                {...props}
            />
        )
    }
)
Button.displayName = "Button"

export { Button, buttonVariants }
