/**
 * api.ts contains functions for making requests to the backend API. It 
 * handles both real requests to the Django backend and mock requests for 
 * local development. It also provides functions for saving and clearing 
 * authentication tokens in localStorage.
 */

// environment variables for the backend API URL and whether to use mock data
// NOTE for local dev: set VITE_USE_MOCK=true in frontend/.env to work with mock data
const API: string = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'  // default to localhost if not set in .env
const USE_MOCK: boolean = import.meta.env.VITE_USE_MOCK === 'true'           // check against env variable

// endpoints and auth scheme for specific actions from the backend
const LOGIN_PATH = '/account/token/'    // get token for login
const REGISTER_PATH = '/account/register/'      // register a new user, but no token because the user is not logged in yet
const AUTH_SCHEME = 'Bearer'            // auth header for the backend

// ===============================================================================
// interfaces for the shape of the payloads sent to and received from the backend
// ===============================================================================

// the backend sends back access and refresh tokens when logging in
export interface AuthTokens {
    access: string     // access token for authenticating requests, lasts for a short time. checked by the backend for every request
    refresh: string    // refresh token for getting a new access token, lasts for a long time. used everytime the access token expires, so the user doesn't have to log in again
}

// options for fetch requests
interface RequestOptions {
    method?: string    // GET, POST, etc.
    body?: string      // JSON string for POST/PUT requests
}

// ===============================================================================
// functions handling localStorage for saving and clearing tokens
// ===============================================================================

// the app checks the token to know if someone is logged in, so save in localStorage
export function saveTokens(tokens: AuthTokens): void {
    localStorage.setItem('token', tokens.access)
    localStorage.setItem('refresh', tokens.refresh)
}
// clear the tokens when logging out
export function clearTokens(): void {
    localStorage.removeItem('token')
    localStorage.removeItem('refresh')
}

// ===========================================================================================
// functions handling all real requests to the backend, redirecting to mock requests if using
// ============================================================================================

// make a real request to django
async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
    // use the fake backend if VITE_USE_MOCK=true, otherwise make a real request to the Django backend
    if (USE_MOCK) return mockRequest<T>(path, options)

    const token = localStorage.getItem('token')  // grab the access token from localStorage if it exists

    let res: Response    // the response from the backend

    try {
        // make the request to the backend with the given path, including auth token if it exists, and the options passed in (method, body, etc.)
        res = await fetch(`${API}${path}`, {
            ...options,
            headers: {
            'Content-Type': 'application/json',
            ...(token ? { Authorization: `${AUTH_SCHEME} ${token}` } : {}),   // add the auth header 'Bearer' if the token exists
            },
        })
    } catch {
        // the request never reached the backend for some reason
        throw new Error("Can't reach the server. Is the backend running?")   // error handled in the frontend, so the user sees a message instead of a blank page
    }

    const data: unknown = await res.json().catch(() => ({}))    // if the response is not JSON, return an empty object instead of throwing an error

    if (!res.ok) throw new Error(getErrorMessage(data))    // if the response is not ok (status code 4xx or 5xx), throw an error with a readable message from the backend
    
    return data as T    // return payload from the backend, which is typed as T (the type of the expected response)
}

// helper for turning whatever the backend sends back into one readable message
function getErrorMessage(data: unknown): string {
    if (typeof data === 'object' && data !== null) {    // check if the response is an object and not null
        const body = data as Record<string, unknown>
        if (typeof body.error === 'string') return body.error    // if the backend sends back an 'error' field, return that
        if (typeof body.detail === 'string') return body.detail  // if the backend sends back a 'detail' field, return that

        for (const key of Object.keys(body)) {
            const value = body[key]
            if (typeof value === 'string') return value                                  // if the backend sends back a field with a string value, return that
            if (Array.isArray(value) && typeof value[0] === 'string') return value[0]    // if the backend sends back a field with an array of strings, return the first string
        }
    }
    return 'Something went wrong.'
}

// ================================================================================================
// fake backend for local development, so we don't have to run the Django backend
// utilizes localStorage to store mock users and their passwords, and returns mock tokens for login
// ================================================================================================

function mockRequest<T>(path: string, options: RequestOptions = {}): T {
    const body: { email?: string; password?: string } = options.body ? JSON.parse(options.body) : {}
    const users: Record<string, string> = JSON.parse(localStorage.getItem('mock_users') || '{}')
    const email = (body.email || '').trim().toLowerCase()

    if (path === REGISTER_PATH) {
        if (!email || (body.password || '').length < 8) {
            throw new Error('Enter an email and a password of at least 8 characters.')
        }
        if (users[email]) throw new Error('An account with that email already exists.')

        users[email] = body.password as string
        localStorage.setItem('mock_users', JSON.stringify(users))
        return { email } as T
    }

    if (path === LOGIN_PATH) {
        if (users[email] !== body.password) throw new Error('Incorrect email or password.')
        return { access: `mock-access-${email}`, refresh: `mock-refresh-${email}` } as T
    }

    throw new Error(`No mock for ${path}`)
}

// ===============================================================================
// below are wrappers for the specific requests the app makes to the backend
// used by components, so they don't have to know the details of the backend API
// ===============================================================================

// register only needs to succeed, so we don't rely on what it sends back
// makes a request expecting an email and password, and returns a promise that resolves to void if successful
export const register = (email: string, password: string): Promise<void> =>
    request<unknown>(REGISTER_PATH, { method: 'POST', body: JSON.stringify({ email, password }) }).then(() => undefined)

// login
export const login = (email: string, password: string): Promise<AuthTokens> =>
    request<AuthTokens>(LOGIN_PATH, { method: 'POST', body: JSON.stringify({ email, password }) })


export interface BackendProgram {
    id: number
    title: string
    host_country: string
    host_city: string
    university_name: string
    term: string
    tuition_cost: string | null
    description: string
    majors: string[]
    source_url: string
}

export interface StudentProfilePayload {
    first_name?: string
    last_name?: string
    major: string
    favorite_program?: number | null
    wishlist_programs?: number[]
    preferences?: Record<string, unknown> | null
}

// StudentProfileSerializer.to_representation() returns nested BackendProgram objects
export interface StudentProfileResponse {
    id: number
    first_name: string
    last_name: string
    major: string
    favorite_program: BackendProgram | null
    wishlist_programs: BackendProgram[]
    preferences: Record<string, unknown> | null
}

// Profile endpoints (from account/urls.py)
export const createProfile = (data: StudentProfilePayload): Promise<StudentProfileResponse> =>
    request<StudentProfileResponse>('/account/profile/create/', {
        method: 'POST',
        body: JSON.stringify(data),
    })

export const getProfile = (): Promise<StudentProfileResponse> =>
    request<StudentProfileResponse>('/account/profile/')

export const updateProfile = (data: Partial<StudentProfilePayload>): Promise<StudentProfileResponse> =>
    request<StudentProfileResponse>('/account/profile/', {
        method: 'PATCH',
        body: JSON.stringify(data),
    })

// Wishlist endpoints (from account/urls.py)
export const addWishlistProgram = (programId: number): Promise<StudentProfileResponse> =>
    request<StudentProfileResponse>(`/account/profile/wishlist/${programId}/`, {
        method: 'POST',
    })

export const removeWishlistProgram = (programId: number): Promise<StudentProfileResponse> =>
    request<StudentProfileResponse>(`/account/profile/wishlist/${programId}/`, {
        method: 'DELETE',
    })

// Program catalog endpoint (confirm '/program/get' vs '/programs/get' in backend/backend/urls.py)
export const getPrograms = (): Promise<BackendProgram[]> =>
    request<BackendProgram[]>('/programs/get')

//Response containing both selected programs
export interface ProgramCompareResponse {
    first_program: BackendProgram
    second_program: BackendProgram
}

// Retrieve two programs for side-by-side comparison
export const comparePrograms = (
    firstId: number,
    secondId: number
): Promise<ProgramCompareResponse> =>
    request<ProgramCompareResponse>(
        `/programs/compare?first=${firstId}&second=${secondId}`
    )

export interface DiscussionCommentResponse {
    id: number
    post: number
    author: number
    author_email: string
    parent: number | null
    body: string
    replies: DiscussionCommentResponse[]
    created_at: string
    updated_at: string
}

// Define discussion post component
export interface DiscussionPostResponse {
    id: number
    program: number | null
    author: number
    author_email: string
    title: string
    body: string
    upvote_count: number
    has_upvoted: boolean
    comments: DiscussionCommentResponse[]
    created_at: string
    updated_at: string
}

// Define the API call
export interface CreateDiscussionPostPayload {
    program: number
    title: string
    body: string
}

// Fetch all discussion posts
export const getDiscussionPosts = (): Promise<DiscussionPostResponse[]> =>
    request<DiscussionPostResponse[]>('/discussion/posts')

// Create a new discussion post
export const createDiscussionPost = (
    data: CreateDiscussionPostPayload
): Promise<DiscussionPostResponse> =>
    request<DiscussionPostResponse>('/discussion/posts', {
        method: 'POST',
        body: JSON.stringify(data),
    })

// Toggle upvote on a post
export const togglePostUpvote = (
    postId: number
): Promise<{ upvoted: boolean; upvote_count: number }> =>
    request<{ upvoted: boolean; upvote_count: number }>(
        `/discussion/posts/${postId}/upvote`,
        { method: 'POST' }
    )

    // Add a comment to a post
export const createDiscussionComment = (
    postId: number,
    body: string,
    parent: number | null = null
): Promise<DiscussionCommentResponse> =>
    request<DiscussionCommentResponse>(`/discussion/posts/${postId}/comments`, {
        method: 'POST',
        body: JSON.stringify({ body, parent }),
    })


// Weather api return
export interface WeatherPayload {
  program_id: number | string | null;
  city: string;
  country: string;
  temperature: number | null;
  feels_like: number | null;
  unit: 'F' | 'C';
  humidity: number | null;
  wind_speed: number | null;
}

export const getLocationWeather = (program_id: number,): Promise<WeatherPayload> =>
    request<WeatherPayload>(`/programs/${program_id}/weather`, { method: 'GET',})

// scholarship status values "SAVED" is the default when you first save one,
// before you've actually applied/heard back
export type ScholarshipStatus = 'SAVED' | 'APPLIED' | 'REJECTED' | 'RECEIVED'

export interface BackendScholarship {
    id: number
    name: string
    description: string
    amount: string          // DRF serializes DecimalField as a string
    deadline: string | null
    link: string            // empty string (not null) when there's no apply link
    program: number | null  // null = standalone, open to any student
    status: ScholarshipStatus | null  // null = this student hasn't saved/applied yet
}

export interface BackendBudgetItem {
    id: number
    label: string
    amount: string
}

// scholarships for a program (includes standalone ones open to anyone)
export const getScholarships = (programId: number): Promise<BackendScholarship[]> =>
    request<BackendScholarship[]>(`/programs/${programId}/scholarships`)

// budget line items for a program
export const getBudget = (programId: number): Promise<BackendBudgetItem[]> =>
    request<BackendBudgetItem[]>(`/programs/${programId}/budget`)

// set/update the logged-in student's status on one scholarship (save, apply, mark received, etc.)
export const setScholarshipStatus = (
    scholarshipId: number,
    status: ScholarshipStatus
): Promise<{ id: number; scholarship: number; status: ScholarshipStatus; updated_at: string }> =>
    request(`/programs/scholarships/${scholarshipId}/status`, {
        method: 'PUT',
        body: JSON.stringify({ status }),
    })

// remove a scholarship from the student's saved list entirely
export const removeScholarshipStatus = (scholarshipId: number): Promise<void> =>
    request<unknown>(`/programs/scholarships/${scholarshipId}/status`, { method: 'DELETE' }).then(() => undefined)