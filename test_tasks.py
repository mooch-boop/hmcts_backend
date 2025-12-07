import pytest
import sqlite3
from unittest.mock import Mock, patch, MagicMock
from database_operations import tasks_operations
from services import tasks_service
from routes.tasks import tasks_bp
from flask import Flask

class TestTasksOperations:
    
    @pytest.fixture
    def mock_connection(self):
        """Mock database connection"""
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        return mock_conn, mock_cursor
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_create_task_success(self, mock_connect_db, mock_connection):
        """Test successful task creation"""
        mock_conn, mock_cursor = mock_connection
        mock_connect_db.return_value = mock_conn
        mock_cursor.lastrowid = 123
        
        result = tasks_operations.create_task(
            "Test Task",
            "Test Description",
            "2024-12-31 23:59:00"
        )
        
        assert result == 123
        mock_cursor.execute.assert_called_once()
        mock_conn.commit.assert_called_once()
        mock_conn.close.assert_called_once()
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_create_task_with_empty_description(self, mock_connect_db, mock_connection):
        """Test creating task with empty description"""
        mock_conn, mock_cursor = mock_connection
        mock_connect_db.return_value = mock_conn
        mock_cursor.lastrowid = 456
        
        result = tasks_operations.create_task(
            "Task Without Description",
            "",
            "2024-12-31 23:59:00"
        )
        
        assert result == 456
        call_args = mock_cursor.execute.call_args[0]
        assert call_args[1][1] == ""
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_mark_complete_success(self, mock_connect_db, mock_connection):
        """Test marking task as complete"""
        mock_conn, mock_cursor = mock_connection
        mock_connect_db.return_value = mock_conn
        
        result = tasks_operations.mark_complete(42)
        
        assert result == 42
        mock_cursor.execute.assert_called_once()
        assert "UPDATE tasks" in mock_cursor.execute.call_args[0][0]
        assert "status = 1" in mock_cursor.execute.call_args[0][0]
        mock_conn.commit.assert_called_once()
        mock_conn.close.assert_called_once()
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_get_tasks_returns_list(self, mock_connect_db, mock_connection):
        """Test retrieving all tasks"""
        mock_conn, mock_cursor = mock_connection
        mock_connect_db.return_value = mock_conn
        
        mock_row1 = {
            'id': 1,
            'title': 'Task 1',
            'description': 'Description 1',
            'status': 0,
            'due_date': '2024-12-31 23:59:00'
        }
        mock_row2 = {
            'id': 2,
            'title': 'Task 2',
            'description': 'Description 2',
            'status': 1,
            'due_date': '2024-12-30 12:00:00'
        }
        
        mock_cursor.fetchall.return_value = [mock_row1, mock_row2]
        
        result = tasks_operations.get_tasks()
        
        assert len(result) == 2
        assert result[0]['title'] == 'Task 1'
        assert result[1]['status'] == 1
        mock_cursor.execute.assert_called_once_with("SELECT * FROM tasks")
        mock_conn.close.assert_called_once()
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_get_tasks_empty_database(self, mock_connect_db, mock_connection):
        """Test retrieving tasks from empty database"""
        mock_conn, mock_cursor = mock_connection
        mock_connect_db.return_value = mock_conn
        mock_cursor.fetchall.return_value = []
        
        result = tasks_operations.get_tasks()
        
        assert result == []
        mock_conn.close.assert_called_once()
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_delete_task_success(self, mock_connect_db, mock_connection):
        """Test deleting a task"""
        mock_conn, mock_cursor = mock_connection
        mock_connect_db.return_value = mock_conn
        
        tasks_operations.delete_task(99)
        
        mock_cursor.execute.assert_called_once()
        assert "DELETE FROM tasks WHERE id = ?" in mock_cursor.execute.call_args[0][0]
        assert mock_cursor.execute.call_args[0][1] == (99,)
        mock_conn.commit.assert_called_once()
        mock_conn.close.assert_called_once()
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_database_connection_error(self, mock_connect_db):
        """Test handling database connection errors"""
        mock_connect_db.side_effect = sqlite3.Error("Connection failed")
        
        with pytest.raises(sqlite3.Error):
            tasks_operations.create_task("Test", "Test", "2024-12-31")


class TestTasksService:
    
    @patch('services.tasks_service.tasks_operations.create_task')
    def test_create_task_service(self, mock_create):
        """Test service layer task creation"""
        mock_create.return_value = 789
        
        result = tasks_service.create_task_service(
            "Service Task",
            "Service Description",
            "2024-12-31 23:59:00"
        )
        
        assert result == 789
        mock_create.assert_called_once_with(
            "Service Task",
            "Service Description",
            "2024-12-31 23:59:00"
        )
    
    @patch('services.tasks_service.tasks_operations.get_tasks')
    def test_get_tasks_service(self, mock_get_tasks):
        """Test service layer get tasks"""
        mock_tasks = [
            {'id': 1, 'title': 'Task 1'},
            {'id': 2, 'title': 'Task 2'}
        ]
        mock_get_tasks.return_value = mock_tasks
        
        result = tasks_service.get_tasks_service()
        
        assert result == mock_tasks
        assert len(result) == 2
        mock_get_tasks.assert_called_once()
    
    @patch('services.tasks_service.tasks_operations.mark_complete')
    def test_mark_complete_service(self, mock_mark_complete):
        """Test service layer mark complete"""
        mock_mark_complete.return_value = 55
        
        result = tasks_service.mark_complete_service(55)
        
        assert result == 55
        mock_mark_complete.assert_called_once_with(55)
    
    @patch('services.tasks_service.tasks_operations.delete_task')
    def test_delete_task_service(self, mock_delete):
        """Test service layer delete task"""
        tasks_service.delete_task_service(77)
        
        mock_delete.assert_called_once_with(77)


class TestTasksRoutes:
    
    @pytest.fixture
    def client(self):
        """Create Flask test client"""
        app = Flask(__name__)
        app.register_blueprint(tasks_bp)
        app.config['TESTING'] = True
        return app.test_client()
    
    def test_status_endpoint(self, client):
        """Test status endpoint"""
        response = client.get('/api/')
        
        assert response.status_code == 200
        assert response.json['status'] == "hmcts backend running"
    
    @patch('services.tasks_service.create_task_service')
    def test_create_task_endpoint(self, mock_service, client):
        """Test create task API endpoint"""
        mock_service.return_value = 100
        
        response = client.post('/api/create_task', json={
            'title': 'API Task',
            'description': 'API Description',
            'due_date': '2024-12-31 23:59:00'
        })
        
        assert response.status_code == 201
        assert response.json['message'] == "Task created successfully"
        mock_service.assert_called_once_with(
            'API Task',
            'API Description',
            '2024-12-31 23:59:00'
        )
    
    @patch('services.tasks_service.create_task_service')
    def test_create_task_missing_description(self, mock_service, client):
        """Test create task without description"""
        mock_service.return_value = 101
        
        response = client.post('/api/create_task', json={
            'title': 'Task Without Description',
            'due_date': '2024-12-31 23:59:00'
        })
        
        assert response.status_code == 201
        call_args = mock_service.call_args[0]
        assert call_args[1] == ''
    
    @patch('services.tasks_service.mark_complete_service')
    def test_mark_complete_endpoint(self, mock_service, client):
        """Test mark complete API endpoint"""
        mock_service.return_value = 25
        
        response = client.put('/api/mark_complete/25')
        
        assert response.status_code == 200
        assert response.json['message'] == "Task marked as complete"
        assert response.json['id'] == 25
        mock_service.assert_called_once_with(25)
    
    @patch('services.tasks_service.mark_complete_service')
    def test_mark_complete_error_handling(self, mock_service, client):
        """Test mark complete error handling"""
        mock_service.side_effect = Exception("Database error")
        
        response = client.put('/api/mark_complete/999')
        
        assert response.status_code == 500
        assert "error" in response.json
    
    @patch('services.tasks_service.get_tasks_service')
    def test_get_tasks_endpoint(self, mock_service, client):
        """Test get tasks API endpoint"""
        mock_tasks = [
            {'id': 1, 'title': 'Task 1', 'status': 0},
            {'id': 2, 'title': 'Task 2', 'status': 1}
        ]
        mock_service.return_value = mock_tasks
        
        response = client.get('/api/get_tasks')
        
        assert response.status_code == 200
        assert len(response.json) == 2
        assert response.json[0]['title'] == 'Task 1'
        mock_service.assert_called_once()
    
    @patch('services.tasks_service.get_tasks_service')
    def test_get_tasks_empty_list(self, mock_service, client):
        """Test get tasks with no tasks"""
        mock_service.return_value = []
        
        response = client.get('/api/get_tasks')
        
        assert response.status_code == 200
        assert response.json == []
    
    @patch('services.tasks_service.delete_task_service')
    def test_delete_task_endpoint(self, mock_service, client):
        """Test delete task API endpoint"""
        response = client.delete('/api/delete_task/33')
        
        assert response.status_code == 200
        assert "Task 33 deleted successfully" in response.json['message']
        mock_service.assert_called_once_with(33)
    
    @patch('services.tasks_service.create_task_service')
    def test_create_task_missing_title(self, mock_service, client):
        """Test create task with missing required field"""
        mock_service.side_effect = sqlite3.IntegrityError("NOT NULL constraint failed: tasks.title")
        
        response = client.post('/api/create_task', json={
            'description': 'No title provided',
            'due_date': '2024-12-31 23:59:00'
        })
        
        assert response.status_code == 400


class TestIntegration:
    """Integration tests for the full stack"""
    
    @pytest.fixture
    def app(self):
        """Create Flask app for integration testing"""
        app = Flask(__name__)
        app.register_blueprint(tasks_bp)
        app.config['TESTING'] = True
        return app
    
    @patch('database_operations.tasks_operations.connect_db')
    def test_full_task_lifecycle(self, mock_connect_db, app):
        """Test creating, retrieving, completing, and deleting a task"""
        client = app.test_client()
    
        mock_conn = Mock()
        mock_cursor = Mock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect_db.return_value = mock_conn
        mock_cursor.lastrowid = 1
        
        with patch('services.tasks_service.tasks_operations.create_task', return_value=1):
            create_response = client.post('/api/create_task', json={
                'title': 'Integration Test Task',
                'description': 'Full lifecycle test',
                'due_date': '2024-12-31 23:59:00'
            })
            assert create_response.status_code == 201

        with patch('services.tasks_service.tasks_operations.get_tasks', 
                   return_value=[{'id': 1, 'title': 'Integration Test Task', 'status': 0}]):
            get_response = client.get('/api/get_tasks')
            assert get_response.status_code == 200
            assert len(get_response.json) == 1
        
        with patch('services.tasks_service.tasks_operations.mark_complete', return_value=1):
            complete_response = client.put('/api/mark_complete/1')
            assert complete_response.status_code == 200
        
        with patch('services.tasks_service.tasks_operations.delete_task'):
            delete_response = client.delete('/api/delete_task/1')
            assert delete_response.status_code == 200


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])