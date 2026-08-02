import math
from flask import Flask, render_template, request, jsonify

app = Flask(__name__, template_folder='../templates', static_folder='../static')

# Constants
H_PLANCK = 6.62607015e-34  # Joule-seconds
H_BAR = H_PLANCK / (2 * math.pi)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/matrix', methods=['POST'])
def calculate_matrix():
    data = request.json
    operation = data.get('operation')
    matrix_a = data.get('matrixA', [])
    matrix_b = data.get('matrixB', [])
    
    try:
        if operation == 'add':
            result = [[matrix_a[i][j] + matrix_b[i][j] for j in range(len(matrix_a[0]))] for i in range(len(matrix_a))]
            return jsonify({'success': True, 'result': result})
            
        elif operation == 'subtract':
            result = [[matrix_a[i][j] - matrix_b[i][j] for j in range(len(matrix_a[0]))] for i in range(len(matrix_a))]
            return jsonify({'success': True, 'result': result})
            
        elif operation == 'multiply':
            rows_a, cols_a = len(matrix_a), len(matrix_a[0])
            rows_b, cols_b = len(matrix_b), len(matrix_b[0])
            if cols_a != rows_b:
                return jsonify({'success': False, 'error': 'Columns of A must equal Rows of B'})
            
            result = [[sum(matrix_a[i][k] * matrix_b[k][j] for k in range(cols_a)) for j in range(cols_b)] for i in range(rows_a)]
            return jsonify({'success': True, 'result': result})
            
        elif operation == 'determinant':
            n = len(matrix_a)
            if n == 2:
                det = matrix_a[0][0]*matrix_a[1][1] - matrix_a[0][1]*matrix_a[1][0]
            elif n == 3:
                a, b, c = matrix_a[0]
                d, e, f = matrix_a[1]
                g, h, i = matrix_a[2]
                det = a*(e*i - f*h) - b*(d*i - f*g) + c*(d*h - e*g)
            else:
                return jsonify({'success': False, 'error': 'Only 2x2 and 3x3 matrices are supported.'})
            return jsonify({'success': True, 'result': det})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/physics', methods=['POST'])
def calculate_physics():
    data = request.json
    formula = data.get('formula')
    inputs = data.get('inputs', {})
    
    try:
        if formula == 'velocity':
            u = float(inputs['u'])
            a = float(inputs['a'])
            t = float(inputs['t'])
            v = u + (a * t)
            return jsonify({'success': True, 'result': f"Final Velocity (v) = {v:.4f} m/s"})
            
        elif formula == 'kinetic_energy':
            m = float(inputs['m'])
            v = float(inputs['v'])
            ke = 0.5 * m * (v ** 2)
            return jsonify({'success': True, 'result': f"Kinetic Energy (E_k) = {ke:.4f} Joules"})
            
        elif formula == 'bragg':
            d = float(inputs['d'])
            theta_deg = float(inputs['theta'])
            n = float(inputs['n'])
            theta_rad = math.radians(theta_deg)
            wavelength = (2 * d * math.sin(theta_rad)) / n
            return jsonify({'success': True, 'result': f"Wavelength (λ) = {wavelength:.6e} meters"})
            
        elif formula == 'de_broglie':
            m = float(inputs['m'])
            v = float(inputs['v'])
            wavelength = H_PLANCK / (m * v)
            return jsonify({'success': True, 'result': f"De Broglie Wavelength (λ) = {wavelength:.6e} meters"})
            
        elif formula == 'numerical_aperture':
            n1 = float(inputs['n1'])
            n2 = float(inputs['n2'])
            if n1 <= n2:
                return jsonify({'success': False, 'error': 'Core refractive index (n1) must be greater than Cladding (n2)'})
            na = math.sqrt(n1**2 - n2**2)
            acceptance_angle = math.degrees(math.asin(na))
            return jsonify({'success': True, 'result': f"Numerical Aperture (NA) = {na:.4f}\nAcceptance Angle (θ_a) = {acceptance_angle:.2f}°"})

        elif formula == 'heisenberg':
            dx = float(inputs['dx'])
            dp = H_BAR / (2 * dx)
            return jsonify({'success': True, 'result': f"Min Uncertainty in Momentum (Δp) ≥ {dp:.6e} kg·m/s"})

    except Exception as e:
        return jsonify({'success': False, 'error': f"Invalid inputs: {str(e)}"})

@app.route('/api/suggest', methods=['POST'])
def suggest_formula():
    text = request.json.get('text', '').lower()
    
    # Extensive JNTUK R23 Sem-1 Mapping Logic
    if any(k in text for k in ['eigen', 'characteristic', 'cayley', 'hamilton']):
        return jsonify({
            'success': True,
            'suggestion': 'Linear Algebra: Eigenvalues & Cayley-Hamilton Theorem',
            'reason': 'JNTUK R23 Unit-1: Characteristic equation |A - λI| = 0 and matrix power verification.',
            'category': 'math'
        })
    elif any(k in text for k in ['rank', 'echelon', 'system', 'homogeneous', 'consistency']):
        return jsonify({
            'success': True,
            'suggestion': 'Linear Algebra: Matrix Rank & System Equations (AX = B)',
            'reason': 'JNTUK R23 Unit-1: Row Echelon reduction and Gauss Elimination method.',
            'category': 'math'
        })
    elif any(k in text for k in ['jacobian', 'partial', 'maxima', 'minima', 'taylor', 'maclaurin', 'lagrange', 'rolle']):
        return jsonify({
            'success': True,
            'suggestion': 'Calculus: Partial Derivatives, Jacobians & Mean Value Theorems',
            'reason': 'JNTUK R23 Unit-2/3: Multivariable calculus expansion and functional dependency J = ∂(u,v)/∂(x,y).',
            'category': 'math'
        })
    elif any(k in text for k in ['de broglie', 'matter wave', 'wave particle', 'quantum', 'schrodinger']):
        return jsonify({
            'success': True,
            'suggestion': 'Quantum Physics: De Broglie Wavelength (λ = h / mv)',
            'reason': 'JNTUK R23 Wave Optics & Quantum Mechanics: Matter wave dual nature calculations.',
            'category': 'physics'
        })
    elif any(k in text for k in ['heisenberg', 'uncertainty', 'position', 'momentum']):
        return jsonify({
            'success': True,
            'suggestion': 'Quantum Physics: Heisenberg Uncertainty Principle (Δx · Δp ≥ ℏ/2)',
            'reason': 'JNTUK R23 Quantum Mechanics: Fundamental physical limit of simultaneous measurement.',
            'category': 'physics'
        })
    elif any(k in text for k in ['fiber', 'fibre', 'core', 'cladding', 'aperture', 'acceptance angle']):
        return jsonify({
            'success': True,
            'suggestion': 'Fiber Optics: Numerical Aperture (NA = √(n₁² - n₂²))',
            'reason': 'JNTUK R23 Lasers & Fiber Optics: Light propagation through optical fibers.',
            'category': 'physics'
        })
    elif any(k in text for k in ['bragg', 'diffraction', 'crystal', 'lattice', 'x-ray']):
        return jsonify({
            'success': True,
            'suggestion': 'Crystal Optics: Bragg’s Law (2d sin θ = nλ)',
            'reason': 'JNTUK R23 Crystallography: X-ray diffraction maxima condition in crystal planes.',
            'category': 'physics'
        })
    elif any(k in text for k in ['newton', 'rings', 'interference', 'thin film', 'refractive index']):
        return jsonify({
            'success': True,
            'suggestion': 'Optics: Thin Film Interference & Newton’s Rings (2μt cos r = nλ)',
            'reason': 'JNTUK R23 Wave Optics: Interference pattern formation in wedge-shaped films.',
            'category': 'physics'
        })
    elif any(k in text for k in ['kinetic', 'velocity', 'energy', 'acceleration', 'speed', 'motion']):
        return jsonify({
            'success': True,
            'suggestion': 'Engineering Dynamics: Kinematics & Kinetic Energy Engine',
            'reason': 'JNTUK R23 Engineering Mechanics & Physics: Classical motion equations.',
            'category': 'physics'
        })
    elif any(k in text for k in ['matrix', 'determinant', 'addition', 'multiplication', 'array']):
        return jsonify({
            'success': True,
            'suggestion': 'Linear Algebra: Matrix Computation Module',
            'reason': 'JNTUK R23 Mathematics: Standard 2D matrix transformation operations.',
            'category': 'math'
        })
    else:
        return jsonify({
            'success': True,
            'suggestion': 'General JNTUK R23 Formula Solver',
            'reason': 'No direct keyword match found. Select directly from Linear Algebra or Physics drop-downs.',
            'category': 'general'
        })

if __name__ == '__main__':
    app.run(debug=True)
