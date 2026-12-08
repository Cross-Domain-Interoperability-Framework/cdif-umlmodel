package cdif;

import java.io.File;
import org.eclipse.emf.common.util.Diagnostic;
import org.eclipse.emf.common.util.URI;
import org.eclipse.emf.ecore.EObject;
import org.eclipse.emf.ecore.resource.Resource;
import org.eclipse.emf.ecore.resource.ResourceSet;
import org.eclipse.emf.ecore.resource.impl.ResourceSetImpl;
import org.eclipse.emf.ecore.util.Diagnostician;
import org.eclipse.uml2.uml.resource.XMI2UMLResource;
import org.eclipse.uml2.uml.resources.util.UMLResourcesUtil;

/**
 * Loads the generated OMG XMI (UML 2.5 / XMI 2.5.1, namespaces 20131001) through Eclipse UML2's XMI2UML resource,
 * which maps the OMG namespaces and the PrimitiveTypes library, and runs the UML2 Diagnostician on every root.
 * Exit code 1 on errors. Usage (from the toolkit root):
 * mvn -q -f generator/tools/uml2val/pom.xml compile exec:java -Dexec.args="$PWD/out/cdif-model.xmi"
 */
public class Main {
    static int errors = 0, warnings = 0;

    public static void main(String[] args) {
        ResourceSet rs = new ResourceSetImpl();
        UMLResourcesUtil.init(rs);
        rs.getResourceFactoryRegistry().getExtensionToFactoryMap().put("xmi", XMI2UMLResource.Factory.INSTANCE);
        Resource r = rs.getResource(URI.createFileURI(new File(args[0]).getAbsolutePath()), true);
        for (Resource.Diagnostic d : r.getErrors()) { System.out.println("LOAD ERROR " + d.getMessage()); errors++; }
        for (Resource.Diagnostic d : r.getWarnings()) { System.out.println("LOAD WARNING " + d.getMessage()); warnings++; }
        for (EObject o : r.getContents()) {
            report(Diagnostician.INSTANCE.validate(o), "");
        }
        System.out.println(errors + " errors, " + warnings + " warnings");
        System.exit(errors > 0 ? 1 : 0);
    }

    static void report(Diagnostic d, String indent) {
        if (d.getSeverity() == Diagnostic.ERROR && d.getChildren().isEmpty()) errors++;
        if (d.getSeverity() == Diagnostic.WARNING && d.getChildren().isEmpty()) warnings++;
        if (d.getSeverity() != Diagnostic.OK && d.getChildren().isEmpty()) {
            System.out.println(indent + (d.getSeverity() == Diagnostic.ERROR ? "ERROR " : "WARNING ") + d.getMessage());
        }
        for (Diagnostic c : d.getChildren()) report(c, indent);
    }
}
