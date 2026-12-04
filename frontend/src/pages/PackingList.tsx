import { useState } from 'react'
import { Link } from 'react-router'
import { mockPrograms } from '../mockData'
import './PackingList.css'

interface PackingItem {
    id: number
    name: string
    checked: boolean
}

interface PackingSection {
    id: string
    title: string
    items: PackingItem[]
}

interface ClimateInfo {
    tempText: string
    season: 'winter' | 'summer' | 'fall' | 'spring' | 'default'
    clothingItems: PackingItem[]
}

const initialSections: PackingSection[] = [
    {
        id: 'section-1',
        title: 'Documents',
        items: [
            { id: 1, name: 'Passport/Visa', checked: false },
            { id: 2, name: 'Travel Insurance', checked: false },
            { id: 3, name: 'Flight Tickets', checked: false },
            { id: 17, name: 'Student ID', checked: false },
            { id: 18, name: 'Emergency Cash Funds', checked: false },
        ],
    },
    {
        id: 'section-2',
        title: 'Clothing',
        items: [],
    },
    {
        id: 'section-3',
        title: 'Toiletries',
        items: [
            { id: 7, name: 'Toothbrush', checked: false },
            { id: 8, name: 'Toothpaste', checked: false },
            { id: 9, name: 'Shampoo', checked: false },
        ],
    },
    {
        id: 'section-4',
        title: 'Electronics',
        items: [
            { id: 10, name: 'Phone', checked: false },
            { id: 11, name: 'Laptop', checked: false },
            { id: 12, name: 'Charger', checked: false },
        ],
    },
    {
        id: 'section-5',
        title: 'Miscellaneous',
        items: [
            { id: 13, name: 'Medication', checked: false },
            { id: 14, name: 'Travel Bag', checked: false },
        ],
    },
    {
        id: 'section-6',
        title: 'Personal Items',
        items: [
            { id: 15, name: 'Camera', checked: false },
            { id: 16, name: 'Notebook', checked: false },
        ],
    },
]

function getClimateAndClothing(country?: string, term?: string): ClimateInfo {
    const termLower = term?.toLowerCase() ?? ''

    if (termLower.includes('winter')) {
        return {
            tempText: country === 'Japan' ? '41°F / 5°C' : '45°F / 7°C',
            season: 'winter',
            clothingItems: [
                { id: 101, name: 'Heavy Winter Coat', checked: false },
                { id: 102, name: 'Thermal Sweaters', checked: false },
                { id: 103, name: 'Gloves & Scarf', checked: false },
                { id: 104, name: 'Warm Boots', checked: false },
            ],
        }
    }

    if (termLower.includes('summer')) {
        return {
            tempText: country === 'Japan' ? '82°F / 28°C' : '84°F / 29°C',
            season: 'summer',
            clothingItems: [
                { id: 105, name: 'Lightweight T-shirts', checked: false },
                { id: 106, name: 'Shorts', checked: false },
                { id: 107, name: 'Sunglasses & Sun Hat', checked: false },
                { id: 108, name: 'Breathable Sneakers / Sandals', checked: false },
            ],
        }
    }

    if (termLower.includes('fall')) {
        return {
            tempText: country === 'Japan' ? '61°F / 16°C' : '64°F / 18°C',
            season: 'fall',
            clothingItems: [
                { id: 109, name: 'Light Jacket / Cardigan', checked: false },
                { id: 110, name: 'Long-Sleeve Shirts', checked: false },
                { id: 111, name: 'Jeans / Trousers', checked: false },
                { id: 112, name: 'Compact Umbrella', checked: false },
            ],
        }
    }

    if (termLower.includes('spring')) {
        return {
            tempText: country === 'Spain' ? '68°F / 20°C' : '63°F / 17°C',
            season: 'spring',
            clothingItems: [
                { id: 113, name: 'Light Windbreaker', checked: false },
                { id: 114, name: 'T-shirts & Layering Tops', checked: false },
                { id: 115, name: 'Comfortable Walking Shoes', checked: false },
            ],
        }
    }

    return {
        tempText: '[X]',
        season: 'default',
        clothingItems: [
            { id: 4, name: 'T-shirts', checked: false },
            { id: 5, name: 'Pants', checked: false },
            { id: 6, name: 'Shoes', checked: false },
        ],
    }
}

function WeatherIcon({ season }: { season: ClimateInfo['season'] }) {
    if (season === 'winter') {
        return (
            <svg viewBox="0 0 64 64" width="90" height="90" fill="none" stroke="#111827" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round">
                <line x1="32" y1="8" x2="32" y2="56" />
                <line x1="8" y1="32" x2="56" y2="32" />
                <line x1="15" y1="15" x2="49" y2="49" />
                <line x1="49" y1="15" x2="15" y2="49" />
                <polyline points="26,14 32,20 38,14" />
                <polyline points="26,50 32,44 38,50" />
                <polyline points="14,26 20,32 14,38" />
                <polyline points="50,26 44,32 50,38" />
            </svg>
        )
    }

    if (season === 'summer') {
        return (
            <svg viewBox="0 0 64 64" width="90" height="90" fill="none" stroke="#111827" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="32" cy="32" r="13" fill="#f5d976" />
                <line x1="32" y1="6" x2="32" y2="13" />
                <line x1="32" y1="51" x2="32" y2="58" />
                <line x1="6" y1="32" x2="13" y2="32" />
                <line x1="51" y1="32" x2="58" y2="32" />
                <line x1="13.6" y1="13.6" x2="18.5" y2="18.5" />
                <line x1="45.5" y1="45.5" x2="50.4" y2="50.4" />
                <line x1="50.4" y1="13.6" x2="45.5" y2="18.5" />
                <line x1="18.5" y1="45.5" x2="13.6" y2="50.4" />
            </svg>
        )
    }

    if (season === 'spring') {
        return (
            <svg viewBox="0 0 64 64" width="90" height="90" fill="none" stroke="#111827" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M18 40h28a10 10 0 0 0 1-19.95A13 13 0 0 0 21.5 17a11 11 0 0 0-3.5 23z" fill="#eaf5fd" />
                <line x1="22" y1="47" x2="19" y2="55" />
                <line x1="32" y1="47" x2="29" y2="55" />
                <line x1="42" y1="47" x2="39" y2="55" />
            </svg>
        )
    }

    return (
        <svg viewBox="0 0 64 64" width="90" height="90" fill="none" stroke="#111827" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="24" cy="24" r="9" fill="#f5d976" />
            <line x1="24" y1="7" x2="24" y2="11" />
            <line x1="11" y1="11" x2="14" y2="14" />
            <line x1="7" y1="24" x2="11" y2="24" />
            <line x1="37" y1="11" x2="34" y2="14" />
            <path d="M20 48h26a10 10 0 0 0 1-19.95A13 13 0 0 0 21.5 25a11 11 0 0 0-1.5 23z" fill="#eaf5fd" />
        </svg>
    )
}

function getSavedUserName(): string {
    // Check common profile object keys in localStorage
    const profileJson =
        localStorage.getItem('profile') ||
        localStorage.getItem('userProfile') ||
        localStorage.getItem('user')

    if (profileJson) {
        try {
            const parsed = JSON.parse(profileJson)
            // Handle nested profile objects (e.g., user.profile.first_name) or flat ones
            const profile = parsed.profile ?? parsed
            const fullName =
                profile.firstName ||
                profile.first_name ||
                profile.name ||
                profile.fullName ||
                profile.username

            if (fullName) return fullName
        } catch {
            // If it was stored as a plain string instead of JSON, return it directly
            if (profileJson.trim()) return profileJson.trim()
        }
    }

    // Fallback to direct string keys
    const directName =
        localStorage.getItem('profile_name') ||
        localStorage.getItem('user_name') ||
        localStorage.getItem('username')

    return directName || 'User'
}


export default function PackingList() {
    const userName = getSavedUserName()
    const selectedID = localStorage.getItem('selected_program')
    const selectedProgram = mockPrograms.find((p) => p.id === selectedID)

    const climate = getClimateAndClothing(
        selectedProgram?.country,
        selectedProgram?.term
    )

    const storageKey = selectedID
        ? `packing_list_sections_${selectedID}`
        : 'packing_list_sections_default'

    const buildDefaultSections = (): PackingSection[] =>
        initialSections.map((sec) =>
            sec.id === 'section-2'
                ? { ...sec, items: climate.clothingItems.map((item) => ({ ...item })) }
                : { ...sec, items: sec.items.map((item) => ({ ...item })) }
        )

    const [sections, setSections] = useState<PackingSection[]>(() => {
        const saved = localStorage.getItem(storageKey)
        return saved ? JSON.parse(saved) : buildDefaultSections()
    })

    const [itemName, setItemName] = useState('')
    const [selectedSection, setSelectedSection] = useState('section-1')

    const handleToggleItem = (sectionId: string, itemId: number) => {
        const updated = sections.map((sec) =>
            sec.id === sectionId
                ? {
                      ...sec,
                      items: sec.items.map((item) =>
                          item.id === itemId
                              ? { ...item, checked: !item.checked }
                              : item
                      ),
                  }
                : sec
        )
        setSections(updated)
        localStorage.setItem(storageKey, JSON.stringify(updated))
    }

    const handleRemoveItem = (sectionId: string, itemId: number) => {
        const updated = sections.map((sec) =>
            sec.id === sectionId
                ? {
                      ...sec,
                      items: sec.items.filter((item) => item.id !== itemId),
                  }
                : sec
        )
        setSections(updated)
        localStorage.setItem(storageKey, JSON.stringify(updated))
    }

    const handleResetDefaults = () => {
        const defaults = buildDefaultSections()
        setSections(defaults)
        localStorage.removeItem(storageKey)
    }

    const handleAddItem = (e: React.FormEvent) => {
        e.preventDefault()
        if (!itemName.trim()) return

        const newItem: PackingItem = {
            id: Date.now(),
            name: itemName.trim(),
            checked: false,
        }

        const updated = sections.map((sec) =>
            sec.id === selectedSection
                ? { ...sec, items: [...sec.items, newItem] }
                : sec
        )
        setSections(updated)
        localStorage.setItem(storageKey, JSON.stringify(updated))
        setItemName('')
    }

    return (
        <div className="packing-page">
            {/* Top Header */}
            <header className="packing-top-bar">
                <Link to="/dashboard" className="header-back-btn">
                    ← Dashboard
                </Link>
                <span>Hello, {userName}</span>
                <div className="header-spacer" />
            </header>

            {/* Main Two-Column Body */}
            <div className="packing-body">
                {/* Left Column */}
                <div className="packing-left">
                    {/* Region Climate Card */}
                    <div className="packing-card climate-card">
                        <div className="card-header-bar">Region Climate</div>
                        <div className="climate-content">
                            <p>
                                <strong>Program Location :</strong>{' '}
                                {selectedProgram
                                    ? `${selectedProgram.name} (${selectedProgram.country})`
                                    : 'No program selected'}
                            </p>
                            <p>
                                <strong>Term Selected:</strong>{' '}
                                {selectedProgram ? selectedProgram.term : 'N/A'}
                            </p>

                            <div className="weather-icon" aria-hidden="true">
                                <WeatherIcon season={climate.season} />
                            </div>

                            <p className="avg-temp">
                                Average Temperature: {climate.tempText}
                            </p>
                        </div>
                    </div>

                    {/* Add an Item Card */}
                    <div className="packing-card add-item-card">
                        <div className="card-header-bar">Add an Item</div>
                        <form className="add-item-form" onSubmit={handleAddItem}>
                            <div className="form-row">
                                <label htmlFor="item-name">Item Name:</label>
                                <input
                                    id="item-name"
                                    type="text"
                                    value={itemName}
                                    onChange={(e) => setItemName(e.target.value)}
                                    placeholder="Enter item..."
                                />
                            </div>

                            <div className="form-row">
                                <label htmlFor="item-category">Category:</label>
                                <select
                                    id="item-category"
                                    value={selectedSection}
                                    onChange={(e) => setSelectedSection(e.target.value)}
                                >
                                    {sections.map((sec) => (
                                        <option key={sec.id} value={sec.id}>
                                            {sec.title}
                                        </option>
                                    ))}
                                </select>
                            </div>

                            <button type="submit" className="add-item-btn">
                                Add Item to List
                            </button>
                        </form>
                    </div>
                </div>

                {/* Right Column: Packing List Grid */}
                <div className="packing-right">
                    <div className="card-header-bar packing-list-header">
                        <span>Packing List</span>
                        <button
                            type="button"
                            className="reset-list-btn"
                            onClick={handleResetDefaults}
                        >
                            Reset to Default
                        </button>
                    </div>

                    <div className="sections-scroll-container">
                        <div className="sections-grid">
                            {sections.map((section) => (
                                <div key={section.id} className="section-box">
                                    <div className="section-box-header">
                                        {section.title}
                                    </div>
                                    <div className="section-items-list">
                                        {section.items.map((item) => (
                                            <div key={item.id} className="item-row">
                                                <label className="item-label">
                                                    <input
                                                        type="checkbox"
                                                        checked={item.checked}
                                                        onChange={() =>
                                                            handleToggleItem(section.id, item.id)
                                                        }
                                                    />
                                                    <span>{item.name}</span>
                                                </label>
                                                <button
                                                    type="button"
                                                    className="remove-item-btn"
                                                    onClick={() =>
                                                        handleRemoveItem(section.id, item.id)
                                                    }
                                                    aria-label={`Remove ${item.name}`}
                                                    title="Remove item"
                                                >
                                                    ×
                                                </button>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}
