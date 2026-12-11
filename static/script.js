
let searchButton = document.getElementById("searchButton");
let cityInput = document.getElementById("cityInput");
let weatherResult = document.getElementById("weatherResult");

// Get weather icon
function getWeatherIcon(condition) {

    condition = condition.toLowerCase();

    if (condition.includes("thunderstorm")) {
        return "⛈️";
    }
    else if (condition.includes("rain") || condition.includes("drizzle")) {
        return "🌧️";
    }
    else if (condition.includes("snow")) {
        return "❄️";
    }
    else if (condition.includes("fog")) {
        return "🌫️";
    }
    else if (condition.includes("cloud") || condition.includes("overcast")) {
        return "☁️";
    }
    else if (condition.includes("clear")) {
        return "☀️";
    }
    else {
        return "🌤️";
    }
}

// Search button click
searchButton.addEventListener("click", function () {

    let city = cityInput.value.trim();

    if (city === "") {
        weatherResult.innerHTML = "<p>Please enter a city name!</p>";
    }
    else {
        getWeather(city);
    }

});

// Allow Enter key to search
cityInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter") {
        searchButton.click();
    }

});

// Get weather from Python backend
async function getWeather(city) {

    try {

        weatherResult.innerHTML = "<p>Loading weather data...</p>";

        let response = await fetch(
            "/weather?city=" + encodeURIComponent(city)
        );

        let data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to get weather data");
        }

        // Current weather
        let currentWeatherHTML =
            "<div class='weather-card'>" +
                "<h2>" + data.city + ", " + data.country + "</h2>" +
                "<h1>" + getWeatherIcon(data.weather_condition) +
                " " + data.temperature + " °C</h1>" +
                "<p>" + data.weather_condition + "</p>" +
                "<p>Feels Like: " + data.feels_like + " °C</p>" +
                "<p>Humidity: " + data.humidity + "%</p>" +
                "<p>Wind Speed: " + data.wind_speed + " km/h</p>" +
            "</div>";

        // Five-day forecast
        let forecastHTML =
            "<h2>5-Day Forecast</h2>" +
            "<div class='forecast-container'>";

        data.forecast.forEach(function (day) {

            forecastHTML +=
                "<div class='weather-card'>" +
                    "<h3>" + day.date + "</h3>" +
                    "<h2>" + getWeatherIcon(day.condition) + "</h2>" +
                    "<p>" + day.condition + "</p>" +
                    "<p>Max: " + day.max_temperature + " °C</p>" +
                    "<p>Min: " + day.min_temperature + " °C</p>" +
                "</div>";

        });

        forecastHTML += "</div>";

        // Display weather
        weatherResult.innerHTML =
            currentWeatherHTML + forecastHTML;

    }

    catch (error) {

        weatherResult.innerHTML =
            "<p class='loading'>Loading weather data</p>";

    }

}
