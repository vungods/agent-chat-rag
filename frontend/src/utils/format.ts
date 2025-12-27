/**
 * Date formatting utilities
 */

/**
 * Format a date string as relative time (e.g., "2m ago", "3d ago")
 * Handles UTC timestamps from backend (without Z suffix)
 */
export function formatRelativeTime(dateStr: string): string {
    // Ensure UTC timezone is properly parsed
    // Backend returns ISO format without Z, but it's UTC
    const isoStr = dateStr.endsWith('Z') ? dateStr : dateStr + 'Z'
    const date = new Date(isoStr)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMs / 3600000)
    const diffDays = Math.floor(diffMs / 86400000)

    if (diffMins < 1) return 'Just now'
    if (diffMins < 60) return `${diffMins}m ago`
    if (diffHours < 24) return `${diffHours}h ago`
    if (diffDays < 7) return `${diffDays}d ago`

    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
    })
}

/**
 * Format date as full date string
 */
export function formatFullDate(dateStr: string): string {
    const isoStr = dateStr.endsWith('Z') ? dateStr : dateStr + 'Z'
    const date = new Date(isoStr)

    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
    })
}

/**
 * Format file size in human readable format
 */
export function formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 B'

    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))

    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`
}
