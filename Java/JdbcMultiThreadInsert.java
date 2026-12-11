import java.sql.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;

public class JdbcMultiThreadInsert {

    static final String URL = "jdbc:postgresql://127.0.0.1:5432/mydb";
    static final String USER = "gaussdb";
    static final String PASS = "MyPass@123";
    static final int THREAD_COUNT = 4;

    public static void main(String[] args) throws Exception {
        System.out.println("=== JDBC Multi-Thread Data Insertion ===");
        System.out.println("Thread count: " + THREAD_COUNT);

        Class.forName("org.postgresql.Driver");

        List<String[]> courses = readCsv("/var/lib/opengauss/crawler_courses.csv");
        List<String[]> students = readCsv("/var/lib/opengauss/crawler_students.csv");

        System.out.println("Courses from CSV: " + courses.size());
        System.out.println("Students from CSV: " + students.size());

        ExecutorService executor = Executors.newFixedThreadPool(THREAD_COUNT);
        List<Future<InsertResult>> futures = new ArrayList<>();

        long startTime = System.currentTimeMillis();

        futures.add(executor.submit(() -> insertCourses(courses)));

        int partSize = students.size() / 3;
        for (int i = 0; i < 3; i++) {
            int from = i * partSize;
            int to = (i == 2) ? students.size() : (i + 1) * partSize;
            List<String[]> subList = students.subList(from, to);
            futures.add(executor.submit(() -> insertStudents(subList)));
        }

        int totalInserted = 0;
        for (Future<InsertResult> f : futures) {
            InsertResult r = f.get();
            totalInserted += r.count;
            System.out.println(r.message);
        }

        long elapsed = System.currentTimeMillis() - startTime;
        System.out.println("\n=== Summary ===");
        System.out.println("Total inserted: " + totalInserted + " rows");
        System.out.println("Time elapsed: " + elapsed + " ms");

        verifyData();

        executor.shutdown();
    }

    static List<String[]> readCsv(String path) throws IOException {
        List<String[]> rows = new ArrayList<>();
        BufferedReader br = new BufferedReader(new InputStreamReader(new FileInputStream(path), "UTF-8"));
        String line;
        boolean first = true;
        while ((line = br.readLine()) != null) {
            if (first) {
                first = false;
                continue;
            }
            if (line.trim().isEmpty()) continue;
            if (line.charAt(0) == '\uFEFF') {
                line = line.substring(1);
            }
            String[] parts = line.split(",", -1);
            rows.add(parts);
        }
        br.close();
        return rows;
    }

    static InsertResult insertCourses(List<String[]> courses) {
        int count = 0;
        int skipped = 0;
        String threadName = Thread.currentThread().getName();
        try (Connection conn = DriverManager.getConnection(URL, USER, PASS)) {
            conn.setAutoCommit(false);
            PreparedStatement psCheck = conn.prepareStatement(
                "SELECT 1 FROM c813 WHERE \"C#\" = ?"
            );
            PreparedStatement psInsert = conn.prepareStatement(
                "INSERT INTO c813 (\"C#\", cname, period, credit, teacher) VALUES (?, ?, ?, ?, ?)"
            );
            for (String[] c : courses) {
                String cno = c[0].trim();
                psCheck.setString(1, cno);
                ResultSet rs = psCheck.executeQuery();
                if (rs.next()) {
                    skipped++;
                    rs.close();
                    continue;
                }
                rs.close();
                psInsert.setString(1, cno);
                psInsert.setString(2, c[1].trim());
                psInsert.setInt(3, Integer.parseInt(c[2].trim()));
                psInsert.setInt(4, Integer.parseInt(c[3].trim()));
                psInsert.setString(5, c[4].trim());
                count += psInsert.executeUpdate();
            }
            conn.commit();
        } catch (Exception e) {
            return new InsertResult(0, "Course insertion FAILED [" + threadName + "]: " + e.getMessage());
        }
        return new InsertResult(count, "Courses inserted [" + threadName + "]: " + count + " (skipped " + skipped + " duplicates)");
    }

    static InsertResult insertStudents(List<String[]> students) {
        int count = 0;
        int skipped = 0;
        String threadName = Thread.currentThread().getName();
        try (Connection conn = DriverManager.getConnection(URL, USER, PASS)) {
            conn.setAutoCommit(false);
            PreparedStatement psCheck = conn.prepareStatement(
                "SELECT 1 FROM s813 WHERE \"S#\" = ?"
            );
            PreparedStatement psInsert = conn.prepareStatement(
                "INSERT INTO s813 (\"S#\", sname, sex, bdate, height, dorm) VALUES (?, ?, ?, ?, ?, ?)"
            );
            for (String[] s : students) {
                String sno = s[0].trim();
                psCheck.setString(1, sno);
                ResultSet rs = psCheck.executeQuery();
                if (rs.next()) {
                    skipped++;
                    rs.close();
                    continue;
                }
                rs.close();
                psInsert.setString(1, sno);
                psInsert.setString(2, s[1].trim());
                psInsert.setString(3, s[2].trim());
                psInsert.setDate(4, java.sql.Date.valueOf(s[3].trim()));
                psInsert.setDouble(5, Double.parseDouble(s[4].trim()));
                psInsert.setString(6, s[5].trim());
                count += psInsert.executeUpdate();
            }
            conn.commit();
        } catch (Exception e) {
            return new InsertResult(0, "Student insertion FAILED [" + threadName + "]: " + e.getMessage());
        }
        return new InsertResult(count, "Students inserted [" + threadName + "]: " + count + " (skipped " + skipped + " duplicates)");
    }

    static void verifyData() {
        try (Connection conn = DriverManager.getConnection(URL, USER, PASS)) {
            Statement stmt = conn.createStatement();
            ResultSet rs = stmt.executeQuery(
                "SELECT 's813' AS tbl, COUNT(*) AS cnt FROM s813 UNION ALL " +
                "SELECT 'c813', COUNT(*) FROM c813 UNION ALL " +
                "SELECT 'sc813', COUNT(*) FROM sc813"
            );
            System.out.println("\n=== Data Verification ===");
            while (rs.next()) {
                System.out.println(rs.getString("tbl") + ": " + rs.getInt("cnt") + " rows");
            }
        } catch (Exception e) {
            System.out.println("Verification FAILED: " + e.getMessage());
        }
    }

    static class InsertResult {
        int count;
        String message;
        InsertResult(int count, String message) {
            this.count = count;
            this.message = message;
        }
    }
}
