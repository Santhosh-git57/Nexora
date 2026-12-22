
import { useState, type FormEvent } from 'react'

const API_URL = 'http://127.0.0.1:8001/api/v1/resumes'

interface UploadResponse {
  message: string
  resume_id: string
  original_filename: string
  stored_filename: string
  file_type: string
  size_bytes: number
  status: string
}

interface Candidate {
  id: number
  resume_id: string
  full_name: string
}

interface CandidateDetails {
  id: number
  resume_id: string
  full_name: string
  email: string | null
  phone: string | null
  created_at: string
  location: string | null
  professional_headline: string | null
  total_experience_years: number | null
  skills: string | string[] | null
  job_titles: string[] | null
  companies: string[] | null
  education_degrees: string[] | null
  education_institutions: string[] | null
  specializations: string[] | null
  graduation_years: string[] | null
  internship_organizations: string[] | null
  internship_roles: string[] | null
  internship_durations: string[] | null
  internship_responsibilities: string[] | null
}

function App() {
  const [file, setFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<UploadResponse | null>(null)
  const [candidate, setCandidate] = useState<CandidateDetails | null>(null)
  const [error, setError] = useState('')
  const [detailError, setDetailError] = useState('')

  const handleUpload = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!file) {
      setError('Please select a resume first.')
      return
    }

    setLoading(true)
    setError('')
    setDetailError('')
    setResult(null)
    setCandidate(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      // Step 1: Upload resume
      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData,
      })

      const data: UploadResponse & { detail?: string } =
        await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Resume upload failed.')
      }

      setResult(data)
      setFile(null)

      const input = document.getElementById(
        'resume-file'
      ) as HTMLInputElement

      if (input) input.value = ''

      // Step 2: Get candidate list
      const listResponse = await fetch(`${API_URL}/candidates`)

      if (!listResponse.ok) {
        throw new Error('Unable to retrieve candidate list.')
      }

      const listData: { candidates: Candidate[] } =
        await listResponse.json()

      // Step 3: Find the newly uploaded candidate
      const uploadedCandidate = listData.candidates.find(
        (item) => item.resume_id === data.resume_id
      )

      if (!uploadedCandidate) {
        throw new Error('Uploaded candidate was not found.')
      }

      // Step 4: Get full parsed candidate details
      const detailResponse = await fetch(
        `${API_URL}/candidates/${uploadedCandidate.id}`
      )

      if (!detailResponse.ok) {
        throw new Error('Unable to retrieve parsed resume details.')
      }

      const detailData: { candidate: CandidateDetails } =
        await detailResponse.json()

      setCandidate(detailData.candidate)

    } catch (err) {
      const message =
        err instanceof Error ? err.message : 'Something went wrong.'

      if (!result) {
        setError(message)
      } else {
        setDetailError(message)
      }
    } finally {
      setLoading(false)
    }
  }

  const displayList = (
    title: string,
    value: string | string[] | null | undefined
  ) => {
    if (!value || (Array.isArray(value) && value.length === 0)) {
      return null
    }

    const items = Array.isArray(value)
  ? value
  : value.split(',').map((item) => item.trim()).filter(Boolean)
    return (
      <div>
        <h3 className="font-semibold text-slate-700 mb-2">
          {title}
        </h3>

        <div className="flex flex-wrap gap-2">
          {items.map((item, index) => (
            <span
              key={`${title}-${index}`}
              className="bg-blue-50 text-blue-700 px-3 py-2 rounded-lg text-sm font-medium"
            >
              {item}
            </span>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center p-5">
      <div className="w-full max-w-2xl bg-white rounded-2xl shadow-xl p-8">

        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-blue-600">
            NEXORA
          </h1>

          <p className="text-slate-600 mt-2">
            Resume Processing Platform
          </p>

          <p className="text-sm text-slate-400 mt-1">
            Upload your resume for automated parsing
          </p>
        </div>

        <form onSubmit={handleUpload}>
          <label
            htmlFor="resume-file"
            className="block text-sm font-semibold text-slate-700 mb-2"
          >
            Select Resume
          </label>

          <input
            id="resume-file"
            type="file"
            accept=".pdf,.docx"
            onChange={(event) => {
              setFile(event.target.files?.[0] || null)
              setError('')
              setDetailError('')
              setResult(null)
              setCandidate(null)
            }}
            className="w-full border border-slate-300 rounded-lg p-3 text-sm"
          />

          <p className="text-xs text-slate-500 mt-2">
            Supported formats: PDF and DOCX (Maximum 10 MB)
          </p>

          {file && (
            <p className="text-sm text-slate-600 mt-3">
              Selected file: {file.name}
            </p>
          )}

          <button
            type="submit"
            disabled={!file || loading}
            className="w-full mt-6 bg-blue-600 text-white font-semibold py-3 rounded-lg hover:bg-blue-700 disabled:bg-slate-400 disabled:cursor-not-allowed"
          >
            {loading ? 'Processing Resume...' : 'Upload and Parse Resume'}
          </button>
        </form>

        {error && (
          <div className="mt-5 bg-red-50 border border-red-200 text-red-700 p-4 rounded-lg text-sm">
            {error}
          </div>
        )}

        {result && (
          <div className="mt-6 bg-green-50 border border-green-200 rounded-lg p-5">
            <h2 className="text-lg font-bold text-green-700 mb-3">
              Resume Processed Successfully!
            </h2>

            <div className="space-y-2 text-sm text-slate-700">
              <p>
                <strong>Filename:</strong> {result.original_filename}
              </p>
              <p>
                <strong>Resume ID:</strong> {result.resume_id}
              </p>
              <p>
                <strong>File Type:</strong> {result.file_type}
              </p>
              <p>
                <strong>File Size:</strong>{' '}
                {(result.size_bytes / 1024).toFixed(2)} KB
              </p>
              <p>
                <strong>Status:</strong> {result.status}
              </p>
            </div>
          </div>
        )}

        {detailError && (
          <div className="mt-5 bg-yellow-50 border border-yellow-200 text-yellow-800 p-4 rounded-lg text-sm">
            Resume uploaded successfully, but candidate details could not be loaded: {detailError}
          </div>
        )}

        {candidate && (
          <div className="mt-6 border border-slate-200 rounded-xl p-6 space-y-6">

            <div>
              <h2 className="text-xl font-bold text-slate-800">
                Parsed Resume Details
              </h2>
              <p className="text-sm text-slate-400 mt-1">
                Candidate ID: {candidate.id}
              </p>
            </div>

            <div className="bg-slate-50 rounded-lg p-4 space-y-2">
              <h3 className="text-lg font-bold text-blue-700">
                {candidate.full_name}
              </h3>

              <p className="text-sm text-slate-600">
                <strong>Email:</strong> {candidate.email || 'Not available'}
              </p>

              <p className="text-sm text-slate-600">
                <strong>Phone:</strong> {candidate.phone || 'Not available'}
              </p>

              <p className="text-sm text-slate-600">
                <strong>Location:</strong> {candidate.location || 'Not available'}
              </p>

              <p className="text-sm text-slate-600">
                <strong>Headline:</strong> {candidate.professional_headline || 'Not available'}
              </p>

              <p className="text-sm text-slate-600">
                <strong>Experience:</strong>{' '}
                {candidate.total_experience_years !== null
                  ? `${candidate.total_experience_years} years`
                  : 'Not available'}
              </p>
            </div>

            {displayList('Skills', candidate.skills)}

            {displayList('Job Titles', candidate.job_titles)}

            {displayList('Companies', candidate.companies)}

            {displayList('Education', candidate.education_degrees)}

            {displayList('Institutions', candidate.education_institutions)}

            {displayList('Specializations', candidate.specializations)}

            {displayList('Graduation Years', candidate.graduation_years)}

            {displayList('Internship Organizations', candidate.internship_organizations)}

            {displayList('Internship Roles', candidate.internship_roles)}

            {displayList('Internship Durations', candidate.internship_durations)}

            {displayList('Internship Responsibilities', candidate.internship_responsibilities)}

            <p className="text-xs text-slate-400 border-t pt-4">
              Resume ID: {candidate.resume_id}
            </p>
          </div>
        )}

        <p className="text-center text-xs text-slate-400 mt-8">
          NEXORA Resume Parsing Service
        </p>

      </div>
    </div>
  )
}

export default App
