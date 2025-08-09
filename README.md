# Restaurant Table Ordering System

A complete production-ready restaurant table ordering system built with Flutter, FastAPI, Supabase, and Firebase.

## 🏗️ System Architecture

This system consists of multiple interconnected components:

- **Table Screens App** (Flutter) - Customer-facing interface on tablets
- **Waiter Mobile App** (Flutter) - Staff mobile application  
- **FastAPI Backend** - API server with business logic
- **Supabase Database** - PostgreSQL with real-time capabilities
- **Firebase** - Push notifications and authentication

## 📱 Features

### Table Screens App
- Browse restaurant menu with categories
- Add items to cart with special instructions
- Place orders directly to kitchen
- Real-time order status tracking
- Call waiter button with push notifications
- Request bill functionality
- Offline-first with automatic sync
- Touch-friendly UI optimized for tablets

### Waiter Mobile App
- Secure login with Supabase Auth
- Receive push notifications for:
  - New orders from tables
  - Waiter call requests
  - Bill requests
- View active tables and pending actions
- Update order status in real-time
- Manage multiple tables simultaneously

### Backend Features
- RESTful API with FastAPI
- Real-time data synchronization
- Secure authentication and authorization
- Push notification management
- Menu management system
- Order processing and tracking
- Admin panel capabilities

## 🚀 Quick Start

### Prerequisites
- Flutter SDK (3.0+)
- Python 3.9+
- Node.js 16+ (for Firebase CLI)
- Supabase account
- Firebase project

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd restaurant-ordering-system
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env
   # Configure your environment variables
   uvicorn main:app --reload
   ```

3. **Table App Setup**
   ```bash
   cd table-app
   flutter pub get
   flutter run
   ```

4. **Waiter App Setup**
   ```bash
   cd waiter-app
   flutter pub get
   flutter run
   ```

For detailed setup instructions, see [Local Development Guide](docs/local-development.md).

## 📁 Project Structure

```
restaurant-ordering-system/
├── backend/                 # FastAPI backend
│   ├── app/
│   ├── models/
│   ├── routers/
│   ├── services/
│   └── requirements.txt
├── table-app/              # Flutter table screens app
│   ├── lib/
│   ├── android/
│   ├── ios/
│   └── pubspec.yaml
├── waiter-app/             # Flutter waiter mobile app
│   ├── lib/
│   ├── android/
│   ├── ios/
│   └── pubspec.yaml
├── shared/                 # Shared utilities and models
│   └── lib/
├── database/               # Database schema and migrations
│   ├── schema.sql
│   ├── seed_data.sql
│   └── policies.sql
├── firebase/               # Firebase configuration
│   └── firebase-config.json
├── docs/                   # Documentation
│   ├── local-development.md
│   ├── production-deployment.md
│   ├── api-documentation.md
│   └── architecture.md
├── .github/workflows/      # CI/CD pipelines
├── docker/                 # Docker configurations
└── scripts/               # Setup and utility scripts
```

## 🔧 Technology Stack

- **Frontend**: Flutter 3.0+ with Provider state management
- **Backend**: FastAPI with Python 3.9+
- **Database**: Supabase (PostgreSQL) with real-time subscriptions
- **Authentication**: Supabase Auth
- **Push Notifications**: Firebase Cloud Messaging
- **Deployment**: Render/Railway (backend), Android/iOS (apps)
- **CI/CD**: GitHub Actions

## 📚 Documentation

- [Local Development Setup](docs/local-development.md)
- [Production Deployment](docs/production-deployment.md)
- [API Documentation](docs/api-documentation.md)
- [Database Schema](docs/database-setup.md)
- [Firebase Setup](docs/firebase-setup.md)
- [Architecture Overview](docs/architecture.md)
- [Troubleshooting](docs/troubleshooting.md)

## 🚀 Deployment

### Backend Deployment
The backend can be deployed to Render, Railway, or any cloud provider supporting Python applications.

### Mobile Apps
- **Table App**: Build for Android tablets and deploy via APK or Google Play Store
- **Waiter App**: Build for Android/iOS and deploy via app stores

See [Production Deployment Guide](docs/production-deployment.md) for detailed instructions.

## 🧪 Testing

```bash
# Backend tests
cd backend && python -m pytest

# Flutter tests
cd table-app && flutter test
cd waiter-app && flutter test

# Integration tests
cd tests && python -m pytest integration/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Check the [Troubleshooting Guide](docs/troubleshooting.md)
- Open an issue on GitHub
- Review the documentation in the `docs/` folder

---

Built with ❤️ for the restaurant industry

