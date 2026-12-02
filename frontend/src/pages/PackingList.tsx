import { useState } from 'react'
import { Link } from 'react-router'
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

const initialSections: PackingSection[] = [
    {
        id: 'section-1',
        title: 'Section 1',
        items: [
            { id: 1, name: '[Item 1]', checked: true },
            { id: 2, name: '[Item 2]', checked: true },
            { id: 3, name: '[Item 3]', checked: true },
        ],
    },
    {
        id: 'section-2',
        title: 'Section 2',
        items: [
            { id: 4, name: '[Item 1]', checked: true },
            { id: 5, name: '[Item 2]', checked: true },
            { id: 6, name: '[Item 3]', checked: true },
        ],
    },
    {
        id: 'section-3',
        title: 'Section 3',
        items: [
            { id: 7, name: '[Item 1]', checked: true },
            { id: 8, name: '[Item 2]', checked: true },
            { id: 9, name: '[Item 3]', checked: true },
        ],
    },
    {
        id: 'section-4',
        title: 'Section 4',
        items: [
            { id: 10, name: '[Item 1]', checked: true },
            { id: 11, name: '[Item 2]', checked: true },
            { id: 12, name: '[Item 3]', checked: true },
        ],
    },
    {
        id: 'section-5',
        title: 'Section 5',
        items: [
            { id: 13, name: '[Item 1]', checked: true },
            { id: 14, name: '[Item 2]', checked: true },
        ],
    },
    {
        id: 'section-6',
        title: 'Section 6',
        items: [
            { id: 15, name: '[Item 1]', checked: true },
            { id: 16, name: '[Item 2]', checked: true },
        ],
    },
]

export default function PackingList() {
    const [sections, setSections] = useState<PackingSection[]>(initialSections)
    const [itemName, setItemName] = useState('')
    const [selectedSection, setSelectedSection] = useState('section-1')

    const handleToggleItem = (sectionId: string, itemId: number) => {
        setSections((prev) =>
            prev.map((sec) =>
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
        )
    }

    const handleAddItem = (e: React.FormEvent) => {
        e.preventDefault()
        if (!itemName.trim()) return

        const newItem: PackingItem = {
            id: Date.now(),
            name: itemName.trim(),
            checked: false,
        }

        setSections((prev) =>
            prev.map((sec) =>
                sec.id === selectedSection
                    ? { ...sec, items: [...sec.items, newItem] }
                    : sec
            )
        )
        setItemName('')
    }

    return (
        <div className="packing-page">
            {/* Top Header */}
            <header className="packing-top-bar">
                <Link to="/dashboard" className="header-back-btn">
                    ← Dashboard
                </Link>
                <span>Hello User</span>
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
                                <strong>Program Location :</strong> [Text Here]
                            </p>
                            <p>
                                <strong>Term Selected:</strong> [Text Here]
                            </p>

                            {/* Weather Icon (Sun behind Cloud) */}
                            <div className="weather-icon" aria-hidden="true">
                                <svg
                                    viewBox="0 0 64 64"
                                    width="110"
                                    height="110"
                                    fill="none"
                                    stroke="#111827"
                                    strokeWidth="3.5"
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                >
                                    <circle cx="24" cy="24" r="9" />
                                    <line x1="24" y1="7" x2="24" y2="11" />
                                    <line x1="11" y1="11" x2="14" y2="14" />
                                    <line x1="7" y1="24" x2="11" y2="24" />
                                    <line x1="37" y1="11" x2="34" y2="14" />
                                    <path
                                        d="M20 48h26a10 10 0 0 0 1-19.95A13 13 0 0 0 21.5 25a11 11 0 0 0-1.5 23z"
                                        fill="#c3e3fa"
                                    />
                                </svg>
                            </div>

                            <p className="avg-temp">Average Temperature: [X]</p>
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
                    <div className="card-header-bar">Packing List</div>
                    <div className="sections-scroll-container">
                        <div className="sections-grid">
                            {sections.map((section) => (
                                <div key={section.id} className="section-box">
                                    <div className="section-box-header">
                                        {section.title}
                                    </div>
                                    <div className="section-items-list">
                                        {section.items.map((item) => (
                                            <label key={item.id} className="item-row">
                                                <input
                                                    type="checkbox"
                                                    checked={item.checked}
                                                    onChange={() =>
                                                        handleToggleItem(section.id, item.id)
                                                    }
                                                />
                                                <span>{item.name}</span>
                                            </label>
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
