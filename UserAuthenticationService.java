// UserAuthenticationService.java
// User authentication and authorization service
// Intentionally includes security, performance, and quality issues

import java.sql.*;
import java.util.*;
import java.security.MessageDigest;
import java.io.*;

public class UserAuthenticationService {
    
    // Hardcoded database credentials (CRITICAL SECURITY ISSUE!)
    private static final String DB_URL = "jdbc:mysql://prod-db.company.com:3306/users";
    private static final String DB_USER = "admin";
    private static final String DB_PASSWORD = "SuperSecret123!";
    
    // Hardcoded encryption key (CRITICAL SECURITY ISSUE!)
    private static final String ENCRYPTION_KEY = "MySecretKey12345";
    
    // API Keys hardcoded (CRITICAL SECURITY ISSUE!)
    private static final String AWS_ACCESS_KEY = "AKIAIOSFODNN7EXAMPLE";
    private static final String AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY";
    
    // Global mutable state (bad practice)
    public static Map<String, User> userCache = new HashMap<>();
    public static List<String> activeSessions = new ArrayList<>();
    
    // Connection object as instance variable (resource leak risk)
    private Connection dbConnection;
    
    // Constructor with no error handling
    public UserAuthenticationService() {
        try {
            dbConnection = DriverManager.getConnection(DB_URL, DB_USER, DB_PASSWORD);
        } catch (SQLException e) {
            e.printStackTrace(); // Just printing stack trace (bad practice)
        }
    }
    
    // SQL Injection vulnerability
    public User authenticateUser(String username, String password) {
        String query = "SELECT * FROM users WHERE username = '" + username + 
                       "' AND password = '" + password + "'"; // SQL INJECTION!
        
        try {
            Statement stmt = dbConnection.createStatement();
            ResultSet rs = stmt.executeQuery(query);
            
            if (rs.next()) {
                User user = new User();
                user.id = rs.getInt("id");
                user.username = rs.getString("username");
                user.password = rs.getString("password"); // Storing password in object (bad!)
                user.email = rs.getString("email");
                user.role = rs.getString("role");
                
                return user;
            }
        } catch (SQLException e) {
            e.printStackTrace(); // Poor error handling
        }
        
        return null;
    }
    
    // Weak password hashing using MD5 (DEPRECATED!)
    public String hashPassword(String password) {
        try {
            MessageDigest md = MessageDigest.getInstance("MD5"); // MD5 is broken!
            byte[] hash = md.digest(password.getBytes());
            
            StringBuilder sb = new StringBuilder();
            for (byte b : hash) {
                sb.append(String.format("%02x", b));
            }
            
            return sb.toString();
        } catch (Exception e) {
            return password; // Returning plain password on error! CRITICAL!
        }
    }
    
    // Inefficient user search - O(n²) complexity
    public List<User> searchUsers(String searchTerm) {
        List<User> results = new ArrayList<>();
        
        // Fetching ALL users from database (inefficient!)
        List<User> allUsers = getAllUsers();
        
        // Nested loops - O(n²) complexity
        for (User user : allUsers) {
            for (String field : getUserFields(user)) {
                if (field.toLowerCase().contains(searchTerm.toLowerCase())) {
                    // Adding duplicates (no check)
                    results.add(user);
                }
            }
        }
        
        return results;
    }
    
    // Fetches ALL users - no pagination (performance issue)
    private List<User> getAllUsers() {
        List<User> users = new ArrayList<>();
        
        try {
            String query = "SELECT * FROM users"; // No LIMIT clause!
            Statement stmt = dbConnection.createStatement();
            ResultSet rs = stmt.executeQuery(query);
            
            while (rs.next()) {
                User user = new User();
                user.id = rs.getInt("id");
                user.username = rs.getString("username");
                user.email = rs.getString("email");
                users.add(user);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        
        return users;
    }
    
    // Returns all fields as strings (inefficient)
    private List<String> getUserFields(User user) {
        List<String> fields = new ArrayList<>();
        fields.add(String.valueOf(user.id));
        fields.add(user.username);
        fields.add(user.email);
        fields.add(user.role);
        return fields;
    }
    
    // Deserialization vulnerability
    public User loadUserFromFile(String filename) {
        try {
            FileInputStream fileIn = new FileInputStream(filename); // Path traversal risk!
            ObjectInputStream in = new ObjectInputStream(fileIn);
            User user = (User) in.readObject(); // Unsafe deserialization!
            in.close();
            fileIn.close();
            return user;
        } catch (Exception e) {
            e.printStackTrace();
            return null;
        }
    }
    
    // No input validation
    public boolean registerUser(String username, String password, String email, String role) {
        // No validation of input! (security issue)
        // No check for existing username (business logic error)
        // No password strength requirements
        
        String hashedPassword = hashPassword(password); // Using weak MD5
        
        String query = "INSERT INTO users (username, password, email, role) VALUES ('" +
                       username + "', '" + hashedPassword + "', '" + email + "', '" + role + "')";
        // SQL Injection vulnerability!
        
        try {
            Statement stmt = dbConnection.createStatement();
            stmt.executeUpdate(query);
            return true;
        } catch (SQLException e) {
            e.printStackTrace();
            return false;
        }
    }
    
    // Hard-coded admin check (bad practice)
    public boolean isAdmin(User user) {
        // Hard-coded admin username (what if it changes?)
        if (user.username.equals("admin") || user.username.equals("superadmin")) {
            return true;
        }
        
        // String comparison for role (case-sensitive, fragile)
        return user.role.equals("ADMIN");
    }
    
    // Race condition - not thread-safe
    public String createSession(User user) {
        // Generating session ID (weak randomness)
        String sessionId = "SESSION_" + System.currentTimeMillis();
        
        // Adding to global list (not thread-safe!)
        activeSessions.add(sessionId);
        userCache.put(sessionId, user); // Storing user object in cache
        
        return sessionId;
    }
    
    // Linear search through sessions - O(n)
    public boolean validateSession(String sessionId) {
        for (String session : activeSessions) {
            if (session.equals(sessionId)) {
                return true;
            }
        }
        return false; // Should use HashSet for O(1) lookup!
    }
    
    // Logging sensitive data (security issue!)
    public void logUserActivity(User user, String activity) {
        String logMessage = "User: " + user.username + 
                           ", Password: " + user.password + // LOGGING PASSWORD!
                           ", Activity: " + activity +
                           ", Email: " + user.email;
        
        System.out.println(logMessage); // Sensitive data in logs!
        
        // Also writing to file without encryption
        try {
            FileWriter fw = new FileWriter("user_activity.log", true);
            fw.write(logMessage + "\n");
            fw.close(); // Should use try-with-resources
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
    
    // Eval-like behavior (security risk)
    public Object executeCommand(String command) {
        // Executing arbitrary commands (CRITICAL VULNERABILITY!)
        try {
            Runtime runtime = Runtime.getRuntime();
            Process process = runtime.exec(command); // Command injection!
            
            BufferedReader reader = new BufferedReader(
                new InputStreamReader(process.getInputStream())
            );
            
            StringBuilder output = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                output.append(line).append("\n");
            }
            
            return output.toString();
        } catch (Exception e) {
            e.printStackTrace();
            return null;
        }
    }
    
    // No proper cleanup (resource leak)
    public void cleanup() {
        // Connection not closed properly
        // Should be in finally block or try-with-resources
        try {
            if (dbConnection != null) {
                dbConnection.close();
            }
        } catch (SQLException e) {
            // Silently swallowing exception
        }
    }
    
    // Inner class with public fields (bad encapsulation)
    public static class User implements Serializable {
        public int id;
        public String username;
        public String password; // Password should NEVER be in memory like this!
        public String email;
        public String role;
        
        // No getters/setters
        // No validation
        // No toString override
        // No equals/hashCode
    }
    
    // Main method for testing (should be in separate test class)
    public static void main(String[] args) {
        UserAuthenticationService service = new UserAuthenticationService();
        
        // Test with potentially malicious input (no validation!)
        User user = service.authenticateUser("admin", "password123");
        
        if (user != null) {
            System.out.println("Login successful!");
            String sessionId = service.createSession(user);
            service.logUserActivity(user, "Login"); // Logs password!
        }
        
        // No cleanup call (resource leak)
    }
}
