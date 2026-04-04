FROM python:3.11-slim

# Set up the working directory inside the container
WORKDIR /app

# Install the 'uv' package manager
RUN pip install uv

# Copy the pyproject requirements over first to leverage Docker layer caching
COPY pyproject.toml uv.lock ./

# Install project dependencies. (The --frozen flag ensures lockfile accuracy)
RUN uv sync --frozen

# Copy the rest of the application files into the container
COPY . .

# Set default command to run the script
CMD ["uv", "run", "python", "main.py"]
