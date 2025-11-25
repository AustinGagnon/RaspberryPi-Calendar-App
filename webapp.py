from flask import Flask, render_template, request, redirect, url_for
from events import EventManager
from users import UserManager

app = Flask(__name__)
event_manager = EventManager()
user_manager = UserManager()

@app.route('/')
def index():
    events = event_manager.get_all_events()
    users = user_manager.get_users()
    # Sort events by date
    sorted_events = dict(sorted(events.items()))
    return render_template('index.html', events=sorted_events, users=users)

@app.route('/users')
def users():
    users = user_manager.get_users()
    return render_template('users.html', users=users)

@app.route('/users/add', methods=['POST'])
def add_user():
    name = request.form['name']
    color = request.form['color']
    user_manager.add_user(name, color)
    return redirect(url_for('users'))

@app.route('/users/delete/<user_id>', methods=['POST'])
def delete_user(user_id):
    user_manager.delete_user(user_id)
    return redirect(url_for('users'))

@app.route('/add', methods=['GET', 'POST'])
def add_event():
    if request.method == 'POST':
        date = request.form['date']
        title = request.form['title']
        user_ids = request.form.getlist('user_ids')
        
        is_all_day = 'is_all_day' in request.form
        start_time = request.form.get('start_time', '')
        duration_minutes = int(request.form.get('duration', 30))
        end_time = ""

        if not is_all_day and start_time:
            try:
                # Calculate end time
                from datetime import datetime, timedelta
                start_dt = datetime.strptime(start_time, "%H:%M")
                end_dt = start_dt + timedelta(minutes=duration_minutes)
                end_time = end_dt.strftime("%H:%M")
            except ValueError:
                pass # Handle invalid time format if needed
        
        event_manager.add_event(date, title, user_ids, start_time, end_time, is_all_day)
        return redirect(url_for('index'))
    
    users = user_manager.get_users()
    return render_template('form.html', users=users)

@app.route('/delete/<date>/<int:index>', methods=['POST'])
def delete_event(date, index):
    event_manager.delete_event(date, index)
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Host 0.0.0.0 allows access from other devices on the network
    app.run(host='0.0.0.0', port=5000, debug=True)
