from flask import Blueprint, render_template

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template(
        "index.html",
        title="OppVest | Opportunity awaits. Invest Intentionally.",
        meta="OppVest helps you discover opportunities across jobs, real estate, and stocks - all in one dashboard with simple calculators and planning tools.",

        subscribe=[
            {"title": "Subscribe",
             "button": "Subscribe",
             "desc": "Receive updates on development progress and release details. No spam. Unsubscribe anytime, hassle free."
             }
        ],

        sign_up=[
            {"title": "Sign Up",
             "button": "Sign Up",
             "desc": "Get early access to demos and new releases, absolutely free.<br><br>"
             }
        ],

        submit=[
            {"title": "Submit Feedback",
             "button": "Submit Feedback",
             "desc": "Have a suggestion or feature request? Do you have another use case for how OppVest can help you reach your financial goals? Let us know what you think!"
             }
        ],

        hook=[
            {"title": "Opportunity awaits. Invest intentionally.",
             "desc": "OppVest helps you discover opportunities across jobs, real estate, and stocks - all in one dashboard with simple calculators and planning tools."
             }
        ],

        value=[
            {"title": "Analyze Real-Time Data",
             "desc": "Find opportunity through data on historical and current trends in the job, real estate, and stock markets, all in one place."},
            {"title": "Calculate Returns and Payoffs",
             "desc": "Use simple, intuitive calculators to assess different options and scenarios for your future goals."},
            {"title": "Plan Your Next Investment",
             "desc": "Bring data and calculations together to develop your wealth building plan."}
        ],

        pricing=[
            {"title": "Free Tier",
             "price": "Price Coming Soon",
             "desc": "This application is currently in development. Details about the Free Tier features will be published soon.<br><br><br>Subscribe to receive updates!"},
            {"title": "Founding Member",
             "price": "$20",
             "desc": "Support the developers during the build. Gain early access to all demos and Pro Tier for one year upon release.<br><br>Sign up now!"},
            {"title": "Pro Tier",
             "price": "Price Coming Soon",
             "desc": "This application is currently in development. Details about the Pro Tier features will be published soon.<br><br><br>Subscribe to receive updates!"}

            # TODO: fix use of <br> in routes to keep button layout on rendered page even horizontally between the three price points.
        ],

        about=[
            {"text": "OppVest is a solo-built app designed to help you invest your <strong>time and money</strong> where they compound most. Instead of juggling tools, OppVest puts job, real estate, and stock data in one place, then pairs it with calculators and calendars to build your wealth plan so you can act with confidence."}
        ],

        features=[
            {"title": "All-in-One Market Analytics Dashboard",
             "differ": "View real-time data from the job market, real estate market, and stock market in one place. No need to swap between different websites and apps.",
             "image": "img/feature-1-market.png",
             "alt": "Dashboard with a combined view of stock, job, and real estate market data.",
             "points": [
                 "Job Market, Real Estate Market, and Stock Market information all in one intuitive dashboard.",
                 "Relevant news updates which affect the markets and your wealth building plan.",
                 "Build custom, aesthetic reports with the data you want. View in app or export to CSV or PDF.",
             ]},
            {"title": "Intuitive Financial Calculators",
             "differ": "Understand your financial options and the potential for returns and losses.",
             "image": "img/feature-2-calculator.jpg",
             "alt": "Calculators providing simple and advanced features to determine your best options.",
             "points": [
                 "Make simple calculations to understand details of financial loans and returns on investments.",
                 "Make advanced calculations using Monte Carlo simulations to evaluate What If? scenarios.",
                 "Compare options and view your calculations on a calendar to visualize your journey."
             ]},
            {"title": "Data-Driven, Integrated Wealth Planning Tool",
             "differ": "Plan your complete wealth building journey with opportunities in all three markets.",
             "image": "img/feature-3-plan.jpg",
             "alt": "Wealth Plan Creator tailored to you and your opportunities.",
             "points": [
                 "Integrate real-time data and financial calculations to build your wealth plan.",
                 "View your wealth plan calendar to visualize your journey and view your estimated net worth throughout.",
                 "Plan for career or salary changes, real estate purchases, and stock market investing to complete your wealth plan."
             ]},

            # TODO: add .avis version of img, use brand designed imgs
        ],

        persona=[
            {"text": "Wondering how OppVest can help you achieve your goals? Check out these customer personas to learn about potential pain points and the solution that OppVest can provide for you."
             }
        ],

        customer=[
            {"title": "Cross-Country Career Change",
             "name": "Meet Jordan",
             "image": "img/customer-1-jordan.avif",
             "desc": "Jordan is a marketing professional living in Chicago whose spouse recently accepted a position in Denver. The move means Jordan needs to find a new job, a new home, and a clear picture of what life will cost in an entirely different city. Instead of juggling multiple websites for job listings, real estate, and cost-of-living data, Jordan uses OppVest.<br><br>With OppVest, Jordan filters job data by city and neighboring suburbs to compare salaries across industries and experience levels. Side-by-side, Jordan browses local real estate listings filtered by price, number of bedrooms, and neighborhood amenities. A built-in cost-of-living comparison helps Jordan see how far each potential salary will actually go in the Denver area. <strong>In one clean dashboard, Jordan can weigh multiple job opportunities, potential homes, and budget projections—making relocation planning simple, informed, and realistic.</strong>"
             },
            {"title": "Pay off Debt or Invest",
             "name": "Meet Priya",
             "image": "img/customer-2-priya.avif",
             "desc": "Priya recently started a new job in Austin with a competitive salary and 401(k) benefits. She’s also managing student loans, an auto loan, and a mortgage. Like many professionals in their 30s, Priya wants to make her money work harder—but isn’t sure whether to focus on debt repayment or investing first.<br><br>OppVest helps Priya answer that question with clarity. Using simple, interactive calculators, she compares side-by-side projections of paying down loans versus investing at historical market returns. Visual charts display how each choice affects her net worth over time, factoring in real interest rates and compounding growth. <strong>OppVest turns financial “what-ifs” into clear, data-driven strategies—so Priya can make confident, informed decisions about her future.</strong>"
             },
            {"title": "Diversify Income with Real Estate",
             "name": "Meet Marcus",
             "image": "img/customer-3-marcus.avif",
             "desc": "Marcus has built a solid portfolio of index funds and wants to diversify by adding a rental property. He’s torn between taking out a mortgage now or investing for a few more years to buy in cash.<br><br>OppVest helps Marcus model both paths. By comparing projected investment growth with mortgage interest costs, Marcus can visualize the timeline and long-term trade-offs of each strategy. A savings calendar shows how long it will take to reach his goal through market investing, while property and rental data from real listings reveal potential income based on local rates for similar homes. <strong>OppVest even estimates how much Marcus should save by analyzing current home prices and forecasting future values using historical market trends—all in one dashboard designed to turn complex decisions into actionable plans.</strong>"
             }
        ],

        developer=[
            {"title": "About the Developer",
             "text": "Hi — I’m the solo developer behind OppVest. Like a lot of people, I wanted a clear way to see how my career, home, and investments connect over time. Every tool I found was either too narrow or too complex, so I started building one myself. OppVest is my way of combining real data with simple planning tools to help people make confident financial moves without getting lost in spreadsheets.",

             "signups": "0",
             "subscriptions": "0",
             "feedback": "0",
             "commit": "11 Oct 2025",
             "feature": "Landing Page: Integrate Mailchimp for Subscriptions"}
        ]
    )
