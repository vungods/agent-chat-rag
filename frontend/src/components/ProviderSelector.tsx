import { useApp } from '../contexts/AppContext'

const PROVIDERS = [
    { id: 'openai', name: 'OpenAI', models: ['gpt-4o-mini', 'gpt-4o', 'gpt-4-turbo'] },
    { id: 'anthropic', name: 'Anthropic', models: ['claude-3-5-sonnet-latest', 'claude-3-opus-latest'] },
]

export function ProviderSelector() {
    const { provider, setProvider, model, setModel } = useApp()

    const currentProvider = PROVIDERS.find(p => p.id === provider) || PROVIDERS[0]

    const handleProviderChange = (newProvider: string) => {
        setProvider(newProvider)
        const p = PROVIDERS.find(pr => pr.id === newProvider)
        if (p) setModel(p.models[0])
    }

    return (
        <div className="flex gap-2">
            <select
                value={provider}
                onChange={(e) => handleProviderChange(e.target.value)}
                className="bg-gray-700 text-white text-sm rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
                {PROVIDERS.map(p => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                ))}
            </select>

            <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="bg-gray-700 text-white text-sm rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
                {currentProvider.models.map(m => (
                    <option key={m} value={m}>{m}</option>
                ))}
            </select>
        </div>
    )
}
