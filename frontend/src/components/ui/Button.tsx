/**
 * Reusable Button component with variants
 */

import { cn } from '../../utils'

type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger'
type ButtonSize = 'sm' | 'md' | 'lg'

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: ButtonVariant
    size?: ButtonSize
    loading?: boolean
    icon?: React.ReactNode
    children?: React.ReactNode
}

const variantStyles: Record<ButtonVariant, string> = {
    primary: `
        bg-gradient-to-r from-blue-600 to-blue-700
        hover:from-blue-500 hover:to-blue-600
        text-white shadow-lg hover:shadow-blue-500/25
        disabled:from-blue-800 disabled:to-blue-800
    `,
    secondary: `
        bg-gray-700 hover:bg-gray-600
        text-white border border-gray-600
        disabled:bg-gray-800
    `,
    ghost: `
        bg-transparent hover:bg-gray-700/50
        text-gray-300 hover:text-white
        disabled:text-gray-600
    `,
    danger: `
        bg-red-600/20 hover:bg-red-600/30
        text-red-400 border border-red-600/50
        disabled:bg-red-800/20
    `,
}

const sizeStyles: Record<ButtonSize, string> = {
    sm: 'px-3 py-1.5 text-sm gap-1.5',
    md: 'px-4 py-2 text-sm gap-2',
    lg: 'px-5 py-2.5 text-base gap-2',
}

export function Button({
    variant = 'primary',
    size = 'md',
    loading = false,
    icon,
    children,
    className,
    disabled,
    ...props
}: ButtonProps) {
    return (
        <button
            className={cn(
                'inline-flex items-center justify-center rounded-lg font-medium',
                'transition-all duration-200',
                'disabled:opacity-50 disabled:cursor-not-allowed',
                variantStyles[variant],
                sizeStyles[size],
                className,
            )}
            disabled={disabled || loading}
            {...props}
        >
            {loading ? (
                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
                    <circle
                        className="opacity-25"
                        cx="12"
                        cy="12"
                        r="10"
                        stroke="currentColor"
                        strokeWidth="4"
                        fill="none"
                    />
                    <path
                        className="opacity-75"
                        fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                </svg>
            ) : icon}
            {children}
        </button>
    )
}

// Icon-only button variant
interface IconButtonProps extends Omit<ButtonProps, 'children'> {
    'aria-label': string
}

export function IconButton({
    variant = 'ghost',
    size = 'md',
    className,
    ...props
}: IconButtonProps) {
    const iconSizes: Record<ButtonSize, string> = {
        sm: 'w-8 h-8',
        md: 'w-10 h-10',
        lg: 'w-12 h-12',
    }

    return (
        <Button
            variant={variant}
            className={cn(iconSizes[size], 'p-0', className)}
            {...props}
        />
    )
}
