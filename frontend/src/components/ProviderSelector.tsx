import { useApp } from '../contexts/AppContext'

const PROVIDERS = [
    {
        id: 'openai',
        name: 'OpenAI',
        models: [
            { id: 'gpt-4o', name: 'GPT-4o' },
            { id: 'gpt-4o-mini', name: 'GPT-4o Mini' },
            { id: 'o1-preview', name: 'o1 Preview' },
            { id: 'o1-mini', name: 'o1 Mini' },
        ]
    },
    {
        id: 'anthropic',
        name: 'Claude',
        models: [
            { id: 'claude-3-5-sonnet-20241022', name: 'Claude 3.5 Sonnet' },
            { id: 'claude-3-5-haiku-20241022', name: 'Claude 3.5 Haiku' },
            { id: 'claude-3-opus-20240229', name: 'Claude 3 Opus' },
        ]
    },
]

export function ProviderSelector() {
    const { provider, setProvider, model, setModel } = useApp()

    const currentProvider = PROVIDERS.find(p => p.id === provider) || PROVIDERS[0]

    const handleProviderChange = (newProvider: string) => {
        setProvider(newProvider)
        const p = PROVIDERS.find(pr => pr.id === newProvider)
        if (p) setModel(p.models[0].id)
    }

    return (
        <div className="flex items-center gap-2">
            <select
                value={provider}
                onChange={(e) => handleProviderChange(e.target.value)}
                className="bg-gray-700/80 text-white text-sm rounded-lg px-3 py-2 border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all cursor-pointer hover:bg-gray-600/80"
            >
                {PROVIDERS.map(p => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                ))}
            </select>

            <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="bg-gray-700/80 text-white text-sm rounded-lg px-3 py-2 border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all cursor-pointer hover:bg-gray-600/80"
            >
                {currentProvider.models.map(m => (
                    <option key={m.id} value={m.id}>{m.name}</option>
                ))}
            </select>
        </div>
    )
}
