const API_BASE_URL = 'http://localhost:8000/api';
let currentSessionId = null;

// Handle resume input type toggle
document.querySelectorAll('input[name="resume-input-type"]').forEach(radio => {
    radio.addEventListener('change', (e) => {
        if (e.target.value === 'text') {
            document.getElementById('resume-text-input').style.display = 'block';
            document.getElementById('resume-file-input').style.display = 'none';
        } else {
            document.getElementById('resume-text-input').style.display = 'none';
            document.getElementById('resume-file-input').style.display = 'block';
        }
    });
});

// Handle analysis form submission
document.getElementById('analysis-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const btn = document.getElementById('analyze-btn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoading = btn.querySelector('.btn-loading');
    
    // Show loading state
    btn.disabled = true;
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline';
    
    try {
        const formData = new FormData();
        
        // Get resume content
        const inputType = document.querySelector('input[name="resume-input-type"]:checked').value;
        if (inputType === 'text') {
            const resumeText = document.getElementById('resume-text').value;
            if (!resumeText.trim()) {
                alert('Please enter your resume text');
                return;
            }
            formData.append('resume_text', resumeText);
        } else {
            const resumeFile = document.getElementById('resume-file').files[0];
            if (!resumeFile) {
                alert('Please select a resume file');
                return;
            }
            formData.append('resume_file', resumeFile);
        }
        
        // Get job description
        const jobDescription = document.getElementById('job-description').value;
        if (!jobDescription.trim()) {
            alert('Please enter a job description');
            return;
        }
        formData.append('job_description', jobDescription);
        
        // Optional fields
        const targetSeniority = document.getElementById('target-seniority').value;
        if (targetSeniority) formData.append('target_seniority', targetSeniority);
        
        const targetLocation = document.getElementById('target-location').value;
        if (targetLocation) formData.append('target_location', targetLocation);
        
        // Make API request
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            let errorMessage = 'Analysis failed';
            try {
                const errorData = await response.json();
                errorMessage = errorData.detail || errorMessage;
            } catch (parseError) {
                // Keep fallback message if response body is not JSON
            }
            throw new Error(errorMessage);
        }
        
        const result = await response.json();
        currentSessionId = result.data.session_id;
        
        // Display results
        displayResults(result.data);
        
        // Hide form, show results
        document.getElementById('analysis-section').style.display = 'none';
        document.getElementById('results-section').style.display = 'block';
        
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        btn.disabled = false;
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
});

function displayResults(data) {
    const container = document.getElementById('results-content');
    
    const html = `
        <div class="score-display">
            <div class="score-label">Overall Match Score</div>
            <div class="score-value">${data.match_score}/100</div>
            <div class="score-label">${getScoreLabel(data.match_score)}</div>
        </div>
        
        <div class="section-title">Overall Assessment</div>
        <p style="font-size: 1.1rem; line-height: 1.8;">${data.assessment}</p>
        
        <div class="section-title">Key Metrics</div>
        <div class="metric-grid">
            <div class="metric-card">
                <div class="metric-label">Required Skills Match</div>
                <div class="metric-value">${data.detailed_metrics.skill_metrics.required_skills_percentage}%</div>
                <div class="metric-label">${data.detailed_metrics.skill_metrics.required_skills_match}/${data.detailed_metrics.skill_metrics.required_skills_total}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Keyword Coverage</div>
                <div class="metric-value">${data.detailed_metrics.keyword_metrics.coverage_percentage}%</div>
                <div class="metric-label">${data.detailed_metrics.keyword_metrics.keyword_matches} matched</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Experience Match</div>
                <div class="metric-value">${data.detailed_metrics.experience_metrics.estimated_total_years} yrs</div>
                <div class="metric-label">${data.detailed_metrics.experience_metrics.required_years} required</div>
            </div>
        </div>
        
        <div class="section-title">Top Strengths</div>
        ${data.strengths.map(strength => `<div class="list-item">${strength}</div>`).join('')}
        
        <div class="section-title">Areas to Address</div>
        ${data.gaps.map(gap => `<div class="list-item gap-item">${gap}</div>`).join('')}
        
        <div class="section-title">ATS Optimization Tips</div>
        ${data.ats_tips.map(tip => `<div class="list-item">${tip}</div>`).join('')}
    `;
    
    container.innerHTML = html;
}

function getScoreLabel(score) {
    if (score >= 80) return 'Excellent Match';
    if (score >= 60) return 'Good Match';
    if (score >= 40) return 'Fair Match';
    return 'Needs Improvement';
}

// Rewrite button handler
document.getElementById('rewrite-btn').addEventListener('click', async () => {
    const btn = document.getElementById('rewrite-btn');
    btn.disabled = true;
    btn.textContent = 'Generating...';
    
    try {
        const response = await fetch(`${API_BASE_URL}/rewrite`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: currentSessionId,
                sections: ['summary', 'experience']
            })
        });
        
        if (!response.ok) {
            let errorMessage = 'Rewrite failed';
            try {
                const errorData = await response.json();
                errorMessage = errorData.detail || errorMessage;
            } catch (parseError) {
                // Keep fallback message if response body is not JSON
            }
            throw new Error(errorMessage);
        }
        
        const result = await response.json();
        displayRewriteResults(result.data);
        document.getElementById('rewrite-section').style.display = 'block';
        document.getElementById('rewrite-section').scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Generate Improved Resume';
    }
});

function displayRewriteResults(data) {
    const container = document.getElementById('rewrite-content');
    
    let html = '';
    
    if (data.summary) {
        html += `
            <div class="section-title">Professional Summary</div>
            <div class="list-item">${data.summary.summary}</div>
            <p style="margin-top: 10px; color: #666;"><strong>Keywords added:</strong> ${data.summary.keywords_added.join(', ')}</p>
        `;
    }
    
    if (data.experience) {
        html += `<div class="section-title">Work Experience</div>`;
        data.experience.rewritten_experiences.forEach(exp => {
            html += `
                <div class="rewrite-comparison">
                    <h3>${exp.title} at ${exp.company}</h3>
                    <div class="original">
                        <h4>Original:</h4>
                        <ul class="bullet-list">
                            ${exp.original_bullets.map(b => `<li>${b}</li>`).join('')}
                        </ul>
                    </div>
                    <div class="improved">
                        <h4>Improved:</h4>
                        <ul class="bullet-list">
                            ${exp.rewritten_bullets.map(b => `<li>${b}</li>`).join('')}
                        </ul>
                    </div>
                    <p style="margin-top: 10px; color: #666;"><strong>Changes:</strong> ${exp.explanation}</p>
                </div>
            `;
        });
    }
    
    container.innerHTML = html;
}

// Interview prep button handler
document.getElementById('interview-btn').addEventListener('click', async () => {
    const btn = document.getElementById('interview-btn');
    btn.disabled = true;
    btn.textContent = 'Generating...';
    
    try {
        const response = await fetch(`${API_BASE_URL}/interview-prep`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                session_id: currentSessionId,
                include_star_stories: true
            })
        });
        
        if (!response.ok) {
            let errorMessage = 'Interview prep generation failed';
            try {
                const errorData = await response.json();
                errorMessage = errorData.detail || errorMessage;
            } catch (parseError) {
                // Keep fallback message if response body is not JSON
            }
            throw new Error(errorMessage);
        }
        
        const result = await response.json();
        displayInterviewPrep(result.data);
        document.getElementById('interview-section').style.display = 'block';
        document.getElementById('interview-section').scrollIntoView({ behavior: 'smooth' });
        
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        btn.disabled = false;
        btn.textContent = 'Get Interview Prep';
    }
});

function displayInterviewPrep(data) {
    const container = document.getElementById('interview-content');
    
    let html = `
        <div class="section-title">Technical Questions</div>
        ${data.technical_questions.map(q => `
            <div class="question-card">
                <span class="topic">${q.topic}</span>
                <h4>${q.question}</h4>
                <div class="prep-notes"><strong>Preparation Notes:</strong> ${q.prep_notes}</div>
            </div>
        `).join('')}
        
        <div class="section-title">Behavioral Questions</div>
        ${data.behavioral_questions.map(q => `
            <div class="question-card">
                <span class="topic">${q.category}</span>
                <h4>${q.question}</h4>
                <div class="prep-notes"><strong>How to Answer:</strong> ${q.prep_notes}</div>
            </div>
        `).join('')}
        
        <div class="section-title">Questions to Ask the Interviewer</div>
        ${data.questions_to_ask_interviewer.map(q => `<div class="list-item">${q}</div>`).join('')}
        
        <div class="section-title">Preparation Tips</div>
        ${data.preparation_tips.map(tip => `<div class="list-item">${tip}</div>`).join('')}
    `;
    
    container.innerHTML = html;
}

// New analysis button
document.getElementById('new-analysis-btn').addEventListener('click', () => {
    document.getElementById('results-section').style.display = 'none';
    document.getElementById('rewrite-section').style.display = 'none';
    document.getElementById('interview-section').style.display = 'none';
    document.getElementById('analysis-section').style.display = 'block';
    document.getElementById('analysis-form').reset();
    currentSessionId = null;
});
