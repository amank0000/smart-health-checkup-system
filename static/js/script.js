document.addEventListener("DOMContentLoaded", () => {
  const canvas = document.getElementById("healthChart");
  if (!canvas || !window.healthChartData || typeof Chart === "undefined") return;
  const d = window.healthChartData;
  const datasets = [
    {label:"BMI", data:d.bmi, borderColor:"#176b87", backgroundColor:"#176b8720", yAxisID:"y", tension:.3},
    {label:"Weight (kg)", data:d.weight, borderColor:"#18a99a", backgroundColor:"#18a99a20", yAxisID:"y1", tension:.3}
  ];
  new Chart(canvas, {
    type:"line",
    data:{labels:d.labels,datasets},
    options:{responsive:true,interaction:{mode:"index",intersect:false},
      plugins:{legend:{position:"bottom"}},
      scales:{y:{title:{display:true,text:"BMI"},position:"left"},
        y1:{title:{display:true,text:"Weight (kg)"},position:"right",grid:{drawOnChartArea:false}}}}
  });
});
