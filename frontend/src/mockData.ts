/**
 * mockData.ts contains mock data for testing and dev of frontend 
 * components. Not used in production
 */

// ==============================================
// shapes of static mock data
// ==============================================

export interface Scholarship {
    id: string
    name: string
    description: string
    amount: number
    deadline: string
    applyUrl: string
}
export interface BudgetItem {
    label: string
    amount: number
}
export interface Program {
    id: string
    name: string
    country: string
    term: string
    cost: number
    scholarships: Scholarship[]
    budget: BudgetItem[]
}
export const mockPrograms: Program[] = [
    {
        id: '1',
        name: 'Study in Tokyo',
        country: 'Japan',
        term: 'Fall 2027',
        cost: 12000,
        scholarships: [
            { id: 's1', name: 'Global Scholars Award', description: 'For students pursuing a semester or year abroad with a strong academic record.', amount: 2000, deadline: 'March 1, 2027', applyUrl: 'https://example.com/apply/global-scholars' },
            { id: 's2', name: 'STEM Abroad Grant', description: 'Supports STEM majors studying abroad in a technical or research-focused program.', amount: 3000, deadline: 'February 15, 2027', applyUrl: 'https://example.com/apply/stem-abroad' },
        ],
        budget: [
            { label: 'Tuition', amount: 8000 },
            { label: 'Housing', amount: 2400 },
            { label: 'Flights', amount: 900 },
            { label: 'Daily Expenses', amount: 1200 },
        ],
    },
    {
        id: '2',
        name: 'Barcelona Immersion',
        country: 'Spain',
        term: 'Spring 2027',
        cost: 9500,
        scholarships: [
            { id: 's3', name: 'European Studies Fund', description: 'For students studying in a European partner program with demonstrated financial need.', amount: 1500, deadline: 'November 1, 2026', applyUrl: 'https://example.com/apply/european-studies' },
            { id: 's4', name: 'Language Immersion Award', description: 'For students enrolled in a language-intensive study abroad track.', amount: 1000, deadline: 'December 20, 2026', applyUrl: 'https://example.com/apply/language-immersion' },
        ],
        budget: [
            { label: 'Tuition', amount: 6000 },
            { label: 'Housing', amount: 1800 },
            { label: 'Flights', amount: 700 },
            { label: 'Daily Expenses', amount: 1000 },
        ],
    },
]