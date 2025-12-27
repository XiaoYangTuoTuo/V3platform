import * as React from "react"
import { cn } from "@/lib/utils"

interface ScrollAreaProps extends React.HTMLAttributes<HTMLDivElement> {
  orientation?: "vertical" | "horizontal" | "both"
}

const ScrollArea = React.forwardRef<HTMLDivElement, ScrollAreaProps>(
  ({ className, orientation = "vertical", children, ...props }, ref) => {
    return (
      <div
        ref={ref}
        className={cn(
          "relative overflow-hidden",
          orientation === "vertical" && "h-full",
          orientation === "horizontal" && "w-full",
          className
        )}
        {...props}
      >
        <div
          className={cn(
            "h-full w-full",
            orientation !== "horizontal" && "overflow-y-auto",
            orientation !== "vertical" && "overflow-x-auto",
            orientation === "both" && "overflow-auto"
          )}
        >
          {children}
        </div>
      </div>
    )
  }
)
ScrollArea.displayName = "ScrollArea"

export { ScrollArea }
