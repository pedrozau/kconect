# kconect

A local P2P video streaming application built with Flask, Tailwind CSS, and Video.js.

## Features

- **Local Streaming**: Stream videos from a local directory with seek support.
- **P2P Discovery**: Discover other kconect peers on the network.
- **Synchronization**: Sync favorites and metadata across peers.
- **Favorites & History**: Keep track of what you watch and like.
- **Thumbnails**: Automatic thumbnail generation using FFmpeg.
- **Responsive UI**: Modern interface built with Tailwind CSS.

## Prerequisites

- Python 3.9+
- FFmpeg (for thumbnail generation)
- Docker (optional)

## Setup

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd kconect
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Build CSS**
   ```bash
   npm run build:css
   # OR for development with auto-rebuild on changes
   npm run watch:css
   ```

5. **Initialize the database**
   ```bash
   flask db upgrade
   ```

6. **Run the server**
   ```bash
   make run
   # OR
   flask run --host=0.0.0.0 --port=5000
   ```

7. **Scan for videos**
   Place your videos in the `videos/` directory (created automatically).
   ```bash
   make scan
   # OR
   flask scan-videos
   ```

8. **Generate thumbnails**
   ```bash
   make thumbnails
   # OR
   flask generate-thumbnails
   ```

9. **Access the app**
   Open [http://localhost:5000](http://localhost:5000) in your browser.

### Docker

1. **Build and run**
   ```bash
   docker-compose up -d --build
   ```

2. **Access**
   Open [http://localhost:5000](http://localhost:5000).

## Configuration

Environment variables can be set in a `.env` file:

- `SECRET_KEY`: Flask secret key.
- `DATABASE_URL`: Database connection string (default: sqlite:///kconect.db).
- `VIDEO_DIR`: Directory containing videos (default: ./videos).
- `THUMBNAIL_DIR`: Directory for thumbnails (default: ./thumbnails).

## API Endpoints

- `GET /api/videos`: List all videos.
- `GET /api/videos/<id>`: Get video metadata.
- `GET /api/videos/<id>/stream`: Stream video content.
- `GET /api/favorites`: List favorites.
- `POST /api/favorites`: Add a favorite.
- `POST /api/p2p/register`: Register a peer.

## License

MIT
