FROM python:3.12-alpine 
 
WORKDIR /app 
 
COPY app/ /app/ 
 
RUN mkdir -p /app/data 
 
EXPOSE 8000 
 
CMD ["python", "monitor.py"]  
