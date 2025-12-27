/**
 * Tool definitions for chat input
 */

import { GlobeAltIcon, BookOpenIcon } from '@heroicons/react/24/solid'
import type { ToolDefinition } from '../types'

export const CHAT_TOOLS: ToolDefinition[] = [
    {
        id: 'none',
        label: 'No Tool',
        icon: null,
        description: 'Regular chat without tools',
    },
    {
        id: 'websearch',
        label: 'Web Search',
        icon: GlobeAltIcon,
        description: 'Search the web for current information',
    },
    {
        id: 'knowledge',
        label: 'Knowledge Base',
        icon: BookOpenIcon,
        description: 'Search your uploaded documents',
    },
]

/**
 * Get tool by ID
 */
export function getToolById(id: string): ToolDefinition | undefined {
    return CHAT_TOOLS.find(t => t.id === id)
}
