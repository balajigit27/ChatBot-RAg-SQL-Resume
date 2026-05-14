import logging
from typing import List, Dict, Optional
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.base import engine

logger = logging.getLogger(__name__)


class SQLService:
    """Service for SQL database interactions"""

    def __init__(self):
        self.engine = engine

    def get_schema_info(self) -> str:
        """Get database schema information"""
        try:
            inspector = inspect(self.engine)
            schema_info = "Database Schema:\n\n"

            for table_name in inspector.get_table_names():
                schema_info += f"Table: {table_name}\n"
                columns = inspector.get_columns(table_name)

                for col in columns:
                    col_type = col["type"]
                    nullable = "NULL" if col["nullable"] else "NOT NULL"
                    schema_info += f"  - {col['name']}: {col_type} {nullable}\n"

                schema_info += "\n"

            return schema_info
        except Exception as e:
            logger.error(f"Error getting schema info: {str(e)}")
            raise

    def execute_query(self, query: str, db: Session) -> List[Dict]:
        """Execute SQL query"""
        try:
            # Sanitize query - only allow SELECT
            if not query.strip().upper().startswith("SELECT"):
                raise ValueError("Only SELECT queries are allowed")

            result = db.execute(text(query))
            rows = result.fetchall()
            columns = result.keys()

            return [dict(zip(columns, row)) for row in rows]
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            raise

    def validate_query(self, query: str) -> bool:
        """Validate SQL query syntax"""
        try:
            if not query.strip().upper().startswith("SELECT"):
                return False

            # Try to parse the query
            with self.engine.connect() as conn:
                conn.execute(text(query).limit(0))
            return True
        except Exception as e:
            logger.warning(f"Query validation failed: {str(e)}")
            return False

    def get_table_names(self) -> List[str]:
        """Get all table names"""
        try:
            inspector = inspect(self.engine)
            return inspector.get_table_names()
        except Exception as e:
            logger.error(f"Error getting table names: {str(e)}")
            raise

    def get_table_columns(self, table_name: str) -> List[Dict]:
        """Get columns for a specific table"""
        try:
            inspector = inspect(self.engine)
            columns = inspector.get_columns(table_name)
            return [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col["nullable"],
                }
                for col in columns
            ]
        except Exception as e:
            logger.error(f"Error getting table columns: {str(e)}")
            raise
