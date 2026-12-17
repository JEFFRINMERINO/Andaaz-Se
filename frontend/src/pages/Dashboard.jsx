
import {
  Mic,
  Upload,
  BookOpen,
  Languages,
  ArrowRight,
  Clock,
  ChefHat,
  Sparkles,
  TrendingUp,
} from "lucide-react";

const recentRecipes = [
  {
    name: "Traditional Sambar",
    language: "Tamil",
    category: "South Indian",
    time: "Today",
    color: "terracotta",
    emoji: "🥘",
  },
  {
    name: "Kerala Avial",
    language: "Malayalam",
    category: "Traditional",
    time: "Yesterday",
    color: "green",
    emoji: "🥗",
  },
  {
    name: "Andhra Chicken Curry",
    language: "Telugu",
    category: "Spicy",
    time: "2 days ago",
    color: "gold",
    emoji: "🍛",
  },
];

function Dashboard() {
  return (
    <div className="dashboard">
      <div className="welcome-section">
        <div>
          <span className="eyebrow">
            <Sparkles size={15} /> PRESERVING TRADITIONS
          </span>
          <h1>Every recipe has a story.</h1>
          <p>
            Preserve the flavours, memories and cooking wisdom
            passed down through generations.
          </p>
          <button className="primary-btn">
            <Mic size={18} /> Record a recipe
          </button>
        </div>

        <div className="welcome-art">
          <span>🍲</span>
          <small>A taste of home</small>
        </div>
      </div>

      <div className="section-heading">
        <div>
          <h2>Your kitchen archive</h2>
          <p>A little progress in preserving tradition.</p>
        </div>
        <TrendingUp size={21} />
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <BookOpen />
          <h3>24</h3>
          <p>Recipes preserved</p>
        </div>
        <div className="stat-card">
          <Languages />
          <h3>5</h3>
          <p>Languages</p>
        </div>
        <div className="stat-card">
          <ChefHat />
          <h3>12</h3>
          <p>Family favourites</p>
        </div>
      </div>

      <div className="section-heading">
        <div>
          <h2>Start preserving</h2>
          <p>Choose how you want to add a family recipe.</p>
        </div>
      </div>

      <div className="action-grid">
        <button className="action-card">
          <span className="action-icon"><Mic /></span>
          <strong>Record a recipe</strong>
          <span>Capture a cooking story in your own language.</span>
          <ArrowRight />
        </button>

        <button className="action-card">
          <span className="action-icon"><Upload /></span>
          <strong>Upload audio</strong>
          <span>Use an existing voice recording.</span>
          <ArrowRight />
        </button>
      </div>

      <div className="section-heading">
        <div>
          <h2>Recently preserved</h2>
          <p>Stories saved in your recipe collection.</p>
        </div>
        <button className="text-btn">
          View all <ArrowRight size={16} />
        </button>
      </div>

      <div className="recipe-grid">
        {recentRecipes.map((recipe) => (
          <div className="recipe-card" key={recipe.name}>
            <div className={`recipe-art ${recipe.color}`}>
              <span>{recipe.emoji}</span>
              <small>{recipe.category}</small>
            </div>
            <div className="recipe-info">
              <span className="recipe-language">
                {recipe.language}
              </span>
              <h3>{recipe.name}</h3>
              <p><Clock size={14} /> {recipe.time}</p>
            </div>
          </div>
        ))}
      </div>

      <p className="mock-notice">
        <Sparkles size={14} />
        Demonstration content. These recipes are currently mock data.
      </p>
    </div>
  );
}

export default Dashboard;
