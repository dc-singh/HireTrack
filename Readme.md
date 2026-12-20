# HireTrack
AI-assisted job-application tracker API.

## Problem
Job seekers track applications across LinkedIn, Naukri and referrals in
spreadsheets — no analytics, no reminders, no fit scoring against JDs.

## Solution (planned)
FastAPI service: JWT-secured CRUD for applications/companies/interviews,
Redis caching + rate limiting, background digest jobs, and LLM endpoints
that parse job descriptions and score resume fit.

## Status
Week 1 — scaffold. Building in public per my 13-week backend roadmap.