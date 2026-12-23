async function calculate(data,signal){
  const response=await fetch("api/solve",{method:"POST",signal,
    headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
  return response.json();
}
