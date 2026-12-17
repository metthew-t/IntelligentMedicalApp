# Contributing to Intelligent Medical System

First off, thank you for considering contributing to the Intelligent Medical System! 🎉

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [How Can I Contribute?](#how-can-i-contribute)
3. [Development Setup](#development-setup)
4. [Coding Standards](#coding-standards)
5. [Commit Messages](#commit-messages)
6. [Pull Request Process](#pull-request-process)
7. [Testing](#testing)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inspiring community for all.

### Our Standards

- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- **Use a clear title** for the issue
- **Describe the exact steps** to reproduce the problem
- **Provide specific examples** to demonstrate the steps
- **Describe the behavior** you observed and what you expected
- **Include screenshots** if relevant
- **Note your environment**: OS, Python version, Node version, etc.

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Use a clear title** for the enhancement
- **Provide a detailed description** of the suggested enhancement
- **Explain why this enhancement would be useful**
- **List some examples** of how it would work

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/AmazingFeature`)
3. **Make your changes**
4. **Test your changes**
5. **Commit with descriptive messages**
6. **Push to your fork**
7. **Open a Pull Request**

## Development Setup

### Backend Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/IntelligentMedicalApp.git
cd IntelligentMedicalApp/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run tests
python manage.py test

# Start server
python manage.py runserver
```

### Frontend Setup

```bash
cd frontend-web

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000/api/v1" > .env

# Run tests
npm test

# Start development server
npm run dev
```

## Coding Standards

### Python (Backend)

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/)
- Use [Black](https://github.com/psf/black) for code formatting
- Use [isort](https://pycqa.github.io/isort/) for import sorting
- Use type hints where appropriate
- Write docstrings for all functions and classes

```python
# Good example
def create_appointment(
    patient_id: str,
    doctor_id: str,
    date: datetime
) -> Appointment:
    """
    Create a new appointment.
    
    Args:
        patient_id: UUID of the patient
        doctor_id: UUID of the doctor
        date: Appointment date and time
        
    Returns:
        Created Appointment object
        
    Raises:
        ValidationError: If appointment slot is not available
    """
    # Implementation
```

### JavaScript/React (Frontend)

- Follow [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)
- Use [ESLint](https://eslint.org/) for linting
- Use [Prettier](https://prettier.io/) for formatting
- Use functional components with hooks
- Write JSDoc comments for complex functions

```javascript
// Good example
/**
 * Fetch patient details by ID
 * @param {string} patientId - Patient UUID
 * @returns {Promise<Patient>} Patient object
 */
const fetchPatient = async (patientId) => {
  const response = await api.get(`/patients/${patientId}/`);
  return response.data;
};
```

### File Structure

```
# Backend
apps/
  app_name/
    models.py
    views.py
    serializers.py
    urls.py
    admin.py
    tests/
      test_models.py
      test_views.py
      test_serializers.py

# Frontend
src/
  components/
    ComponentName/
      ComponentName.jsx
      ComponentName.test.jsx
      index.js
  pages/
  services/
  utils/
```

## Commit Messages

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks

### Examples

```
feat(appointments): add appointment cancellation feature

Implemented appointment cancellation with reason tracking
and notification to both patient and doctor.

Closes #123
```

```
fix(chatbot): resolve Arabic RTL display issue

Fixed text direction for Arabic language in chat interface.
Now properly displays RTL text with correct alignment.

Fixes #456
```

## Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all tests pass**
4. **Update CHANGELOG.md** with notable changes
5. **Request review** from maintainers
6. **Address review comments**
7. **Squash commits** if requested
8. **Wait for approval** and merge

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] All tests pass
- [ ] New tests added
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests added/updated
```

## Testing

### Backend Tests

```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.patients

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

### Frontend Tests

```bash
# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test file
npm test ComponentName.test.jsx
```

### Manual Testing

Before submitting a PR:

1. Test all affected features manually
2. Test on different browsers (Chrome, Firefox, Safari)
3. Test on mobile devices
4. Test with different language settings
5. Check for console errors

## Style Guidelines

### Python

```python
# Use descriptive variable names
patient_count = Patient.objects.count()  # Good
pc = Patient.objects.count()  # Bad

# Use list comprehensions when appropriate
active_patients = [p for p in patients if p.is_active]  # Good

# Keep functions small and focused
def validate_appointment_time(appointment_time):
    """Single responsibility"""
    pass
```

### JavaScript

```javascript
// Use const/let, not var
const API_URL = 'http://localhost:8000';  // Good
let userCount = 0;  // Good
var x = 1;  // Bad

// Use arrow functions
const fetchData = async () => {};  // Good

// Destructure when possible
const { name, email } = user;  // Good
```

### CSS/Tailwind

```jsx
// Use Tailwind utility classes
<div className="flex items-center justify-between p-4">  // Good

// Avoid inline styles
<div style={{ display: 'flex' }}>  // Avoid if possible
```

## Documentation

### Code Comments

- Comment **why**, not **what**
- Keep comments up to date
- Remove commented-out code
- Use clear, concise language

### API Documentation

- Document all endpoints
- Include request/response examples
- Note authentication requirements
- List possible error codes

### README Updates

Update README.md when:
- Adding new features
- Changing setup process
- Updating dependencies
- Modifying configuration

## Questions?

Feel free to:
- Open an issue for discussion
- Ask in pull request comments
- Contact maintainers directly

## Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in documentation

Thank you for contributing! 🎉
