import { useApp } from '../contexts/AppContext'

export function ProviderSelector() {
    const {
        provider, setProvider,
        model, setModel,
        availableProviders,
        loadingModels,
        loadingPreference,
    } = useApp()

    // Find current provider data
    const currentProvider = availableProviders.find(p => p.provider === provider)
    const models = currentProvider?.models || []

    if (loadingModels || loadingPreference) {
        return (
            <div className="flex items-center gap-2 text-gray-400 text-sm">
                <span className="animate-pulse">Loading models...</span>
            </div>
        )
    }

    if (availableProviders.length === 0) {
        return (
            <div className="text-gray-400 text-sm">No models available</div>
        )
    }

    return (
        <div className="flex items-center gap-2">
            <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                className="bg-gray-700/80 text-white text-sm rounded-lg px-3 py-2 border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all cursor-pointer hover:bg-gray-600/80"
            >
                {availableProviders.map(p => (
                    <option key={p.provider} value={p.provider}>{p.provider_name}</option>
                ))}
            </select>

            <select
                value={model}
                onChange={(e) => setModel(e.target.value)}
                className="bg-gray-700/80 text-white text-sm rounded-lg px-3 py-2 border border-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all cursor-pointer hover:bg-gray-600/80"
            >
                {models.map(m => (
                    <option key={m.model} value={m.model}>{m.name}</option>
                ))}
            </select>
        </div>
    )
}
