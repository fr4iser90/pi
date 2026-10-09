{ pkgs ? import <nixpkgs> {} }:

let
  pythonEnv = pkgs.python3.withPackages (ps: with ps; [
    # Essential dependencies
    fastapi
    uvicorn
    sqlalchemy
    aiosqlite
    python-dotenv
    pydantic
    
    # Scientific computing for Pi algorithm research
    numpy
    scipy
    mpmath
    sympy
    pandas
    matplotlib
    gmpy2  # Fast arbitrary precision arithmetic
    
    # Machine Learning (optional - uncomment if needed)
    # torch  # Very large, uncomment only if needed
    scikit-learn
    
    # Testing
    pytest
    
    # Development tools
    black
    mypy
    pylint
  ]);
in
pkgs.mkShell {
  buildInputs = [
    pythonEnv
    pkgs.nodejs_20
    pkgs.nodePackages.npm
    pkgs.nodePackages.typescript
    pkgs.nodePackages.typescript-language-server
    pkgs.docker
    pkgs.docker-compose
    pkgs.figlet
    pkgs.lolcat
  ];
  
  shellHook = ''
    # Set PYTHONPATH to include the project root
    export PYTHONPATH="$PWD:$PYTHONPATH"

    # --- Development Aliases ---
    alias dev-fe="cd frontend && npm run dev"
    alias dev-be="cd backend && uvicorn main:app --reload --port 8000"
    alias dev-all="tmux new-session -d -s vibejam 'cd frontend && npm run dev' \; split-window -h 'cd backend && uvicorn main:app --reload --port 8000' \; attach"
    
    # --- Frontend Aliases ---
    alias fe-install="cd frontend && npm install"
    alias fe-dev="cd frontend && npm run dev"
    alias fe-build="cd frontend && npm run build"
    alias fe-lint="cd frontend && npm run lint"
    
    # --- Backend Aliases ---
    alias be-install="cd backend && pip install -r requirements.txt"
    alias be-dev="cd backend && uvicorn main:app --reload"
    alias be-test="cd backend && pytest"
    alias be-lint="cd backend && pylint **/*.py"
    
    # --- Docker Aliases ---
    alias d-up="docker-compose up"
    alias d-upd="docker-compose up -d"
    alias d-down="docker-compose down"
    alias d-build="docker-compose build"
    alias d-logs="docker-compose logs -f"
    alias d-ps="docker-compose ps"
    alias d-restart="docker-compose restart"
    alias d-clean="docker-compose down -v --remove-orphans"
    
    # --- Hot Reload Aliases ---
    alias hot-fe="cd frontend && npm run dev -- --host"
    alias hot-be="cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000"
    alias hot-all="tmux new-session -d -s vibejam 'cd frontend && npm run dev -- --host' \; split-window -h 'cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000' \; attach"
    
    # --- Git Aliases ---
    alias gs="git status"
    alias ga="git add"
    alias gc="git commit"
    alias gp="git push"
    alias gl="git pull"
    
    # --- Cache Cleaning Function ---
    clean-caches() {
      echo "Cleaning caches..."
      find . -type d -name "__pycache__" -exec rm -rf {} +
      find . -type d -name "node_modules" -exec rm -rf {} +
      find . -type d -name ".pytest_cache" -exec rm -rf {} +
      echo "Cache cleaning complete."
    }

  '';
} 